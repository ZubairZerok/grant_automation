import sys

with open('d:/bau-research-engine/api/main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
in_scholars = False
in_scholar_detail = False

new_scholars = '''@app.get("/api/scholars")
def scholars(
    sort: str = Query("total_citations"),
    dir: str = Query("desc"),
    limit: int = Query(200, le=2000),
    offset: int = Query(0),
    search: str = Query(""),
    bau_only: int = Query(0),  # 1 = show only BAU faculty
    institution: str = Query(None), # filter by specific institution slug
    topic: str = Query(""), # filter by specific topic slug
):
    SORT_COLUMNS = {
        "total_citations": "ss.total_citations",
        "total_papers": "ss.total_papers",
        "h_index": "ss.h_index",
        "topic_count": "ss.topic_count",
        "affiliation": "affiliation",
        "velocity": "ss.velocity_score",
    }
    sort_col = SORT_COLUMNS.get(sort, "ss.total_citations")
    sort_dir = "ASC" if dir.lower() == "asc" else "DESC"
    
    with get_db() as db:
        # Check if scholar_profiles table exists
        has_profiles = db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='scholar_profiles'"
        ).fetchone() is not None

        profile_join = "LEFT JOIN scholar_profiles sp ON ss.author_id = sp.author_id" if has_profiles else ""

        if has_profiles:
            select_cols = """
                SELECT a.id, a.name, a.is_bau_faculty,
                       ss.total_papers, ss.total_citations,
                       ss.h_index, ss.h_index_5yr, ss.i10_index,
                       ss.commercial_impact_score, ss.topic_count,
                       ss.first_pub_year, ss.last_pub_year, ss.velocity_score,
                       sp.google_scholar_url, sp.is_bau, sp.use_bau_logo,
                       COALESCE(sp.affiliation, inst.institution_name) AS affiliation,
                       sp.photo_url, sp.designation, sp.department, sp.email,
                       sp.orcid_id, sp.research_gate_url, sp.employee_id,
                       inst.institution_slug
            """
        else:
            select_cols = """
                SELECT a.id, a.name, a.is_bau_faculty,
                       ss.total_papers, ss.total_citations,
                       ss.h_index, ss.h_index_5yr, ss.i10_index,
                       ss.commercial_impact_score, ss.topic_count,
                       ss.first_pub_year, ss.last_pub_year, ss.velocity_score,
                       inst.institution_slug, inst.institution_name AS affiliation
            """

        filter_inst = institution if institution and institution != "bau" else ""

        from_clause = f"""
            FROM scholar_stats ss
            JOIN authors a ON ss.author_id = a.id
            LEFT JOIN (
                SELECT ii.author_id, ii.match_slug AS institution_slug, i.name AS institution_name
                FROM (
                    SELECT ai.author_id,
                           COALESCE(
                               MAX(CASE WHEN ai.institution_slug = ? THEN ai.institution_slug END),
                               MAX(CASE WHEN ai.institution_slug = 'bau' THEN 'bau' END),
                               MAX(CASE WHEN ai.is_primary = 1 THEN ai.institution_slug END),
                               MIN(ai.institution_slug)
                           ) AS match_slug
                    FROM author_institutions ai
                    GROUP BY ai.author_id
                ) ii
                JOIN institutions i ON i.slug = ii.match_slug
            ) inst ON inst.author_id = CAST(a.id AS TEXT)
            {profile_join}
        """

        where_clauses = [
            "(a.is_bau_faculty = 1 OR EXISTS (SELECT 1 FROM author_institutions ai_base WHERE ai_base.author_id = CAST(a.id AS TEXT)))"
        ]
        
        # Start params_list with the filter_inst for the CTE above
        params_list = [filter_inst]

        if search.strip():
            s = f"%{search.strip()}%"
            where_clauses.append("(a.name LIKE ? OR inst.institution_name LIKE ?)")
            params_list.extend([s, s])

        if bau_only == 1:
            where_clauses.append("a.is_bau_faculty = 1")

        if institution:
            if institution == "bau":
                where_clauses.append("a.is_bau_faculty = 1")
            else:
                where_clauses.append(
                    "EXISTS (SELECT 1 FROM author_institutions ai_f "
                    "WHERE ai_f.author_id = CAST(a.id AS TEXT) AND ai_f.institution_slug = ?)"
                )
                params_list.append(institution)

        if topic:
            where_clauses.append(
                "EXISTS (SELECT 1 FROM paper_authors pa_t "
                "JOIN papers p_t ON pa_t.paper_id = p_t.id "
                "WHERE pa_t.author_id = a.id AND p_t.topic_slug = ?)"
            )
            params_list.append(topic)

        where = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

        # Make a copy for counting
        count_params = list(params_list[1:]) # Drop filter_inst for count query
        params_list.extend([limit, offset])

        rows = db.execute(f"""
            {select_cols}
            {from_clause}
            {where}
            ORDER BY {sort_col} {sort_dir}
            LIMIT ? OFFSET ?
        """, params_list).fetchall()

        # --- FAST COUNT LOGIC ---
        count_q = f"SELECT COUNT(*) FROM scholar_stats ss JOIN authors a ON ss.author_id = a.id {where}"
        
        # In the count_q we cannot use inst CTE because we omitted the CTE joins.
        # But wait, search uses inst.institution_name. If there is a search, we need a slightly different count query.
        if search.strip():
            count_q = f"""
                SELECT COUNT(*) FROM scholar_stats ss 
                JOIN authors a ON ss.author_id = a.id 
                WHERE (a.is_bau_faculty = 1 OR EXISTS (SELECT 1 FROM author_institutions ai_base WHERE ai_base.author_id = CAST(a.id AS TEXT)))
            """
            
            s = f"%{search.strip()}%"
            count_q += " AND (a.name LIKE ? OR EXISTS (SELECT 1 FROM author_institutions ai2 JOIN institutions i2 ON ai2.institution_slug = i2.slug WHERE ai2.author_id = CAST(a.id AS TEXT) AND i2.name LIKE ?))"
            
            count_params_new = [s, s]
            
            if bau_only == 1 or institution == "bau":
                count_q += " AND a.is_bau_faculty = 1"
            elif institution:
                count_q += " AND EXISTS (SELECT 1 FROM author_institutions ai_f WHERE ai_f.author_id = CAST(a.id AS TEXT) AND ai_f.institution_slug = ?)"
                count_params_new.append(institution)
                
            if topic:
                count_q += " AND EXISTS (SELECT 1 FROM paper_authors pa_t JOIN papers p_t ON pa_t.paper_id = p_t.id WHERE pa_t.author_id = a.id AND p_t.topic_slug = ?)"
                count_params_new.append(topic)
                
            count_params = count_params_new
        else:
            # Reconstruct simple count_q without inst
            count_q = "SELECT COUNT(*) FROM scholar_stats ss JOIN authors a ON ss.author_id = a.id WHERE (a.is_bau_faculty = 1 OR EXISTS (SELECT 1 FROM author_institutions ai_base WHERE ai_base.author_id = CAST(a.id AS TEXT)))"
            count_params_new = []
            
            if bau_only == 1 or institution == "bau":
                count_q += " AND a.is_bau_faculty = 1"
            elif institution:
                count_q += " AND EXISTS (SELECT 1 FROM author_institutions ai_f WHERE ai_f.author_id = CAST(a.id AS TEXT) AND ai_f.institution_slug = ?)"
                count_params_new.append(institution)
                
            if topic:
                count_q += " AND EXISTS (SELECT 1 FROM paper_authors pa_t JOIN papers p_t ON pa_t.paper_id = p_t.id WHERE pa_t.author_id = a.id AND p_t.topic_slug = ?)"
                count_params_new.append(topic)
                
            count_params = count_params_new

        total = db.execute(count_q, count_params).fetchone()[0]

        return {"total": total, "scholars": rows_to_list(rows)}
'''

new_scholar_detail = '''@app.get("/api/scholars/{author_id}")
def scholar_detail(author_id: int):
    with get_db() as db:
        author = db.execute("SELECT * FROM authors WHERE id=?", (author_id,)).fetchone()
        if not author:
            raise HTTPException(404, "Scholar not found")
        stats = db.execute("SELECT * FROM scholar_stats WHERE author_id=?", (author_id,)).fetchone()
        papers = db.execute("""
            SELECT p.id, p.title, p.year, p.citations, p.journal, p.topic_slug, p.doi,
                   p.work_type, p.is_peer_reviewed, p.open_access_status
            FROM paper_authors pa JOIN papers p ON pa.paper_id = p.id
            WHERE pa.author_id = ?
            ORDER BY p.citations DESC
        """, (author_id,)).fetchall()
        topics_list = db.execute("""
            SELECT DISTINCT p.topic_slug FROM paper_authors pa
            JOIN papers p ON pa.paper_id = p.id
            WHERE pa.author_id = ?
        """, (author_id,)).fetchall()

        # Profile data
        has_profiles = db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='scholar_profiles'"
        ).fetchone() is not None
        profile = row_to_dict(db.execute(
            "SELECT * FROM scholar_profiles WHERE author_id=?", (author_id,)
        ).fetchone()) if has_profiles else {}

        # All True Affiliations (removed the is_bau_faculty blocker so BAU shows for everyone)
        affiliations = db.execute("""
            SELECT ai.institution_slug, i.name as institution_name, ai.raw_affiliation_string, ai.is_primary
            FROM author_institutions ai
            JOIN institutions i ON ai.institution_slug = i.slug
            WHERE ai.author_id = ?
            ORDER BY ai.is_primary DESC
        """, (str(author_id),)).fetchall()

        # Co-authors
        coauthors = db.execute("""
            SELECT a2.id, a2.name, ss2.total_citations, COUNT(*) as shared_papers
            FROM paper_authors pa1
            JOIN paper_authors pa2 ON pa1.paper_id = pa2.paper_id AND pa2.author_id != pa1.author_id
            JOIN authors a2 ON pa2.author_id = a2.id
            LEFT JOIN scholar_stats ss2 ON a2.id = ss2.author_id
            WHERE pa1.author_id = ?
            GROUP BY a2.id ORDER BY shared_papers DESC LIMIT 8
        """, (author_id,)).fetchall()

        # Methods & Tools used (filtered defensively to globally used > 1)
        methods = db.execute("""
            SELECT sm.method_name as name, sm.category, COUNT(*) as count
            FROM paper_authors pa
            JOIN statistical_methods sm ON pa.paper_id = sm.paper_id
            WHERE pa.author_id = ? AND sm.method_name IN (
                SELECT method_name FROM statistical_methods GROUP BY method_name HAVING COUNT(*) > 1
            )
            GROUP BY sm.method_name, sm.category
            ORDER BY count DESC
        """, (author_id,)).fetchall()

        return {
            "author": row_to_dict(author),
            "stats": row_to_dict(stats),
            "papers": rows_to_list(papers),
            "topics": [r[0] for r in topics_list],
            "profile": profile,
            "affiliations": rows_to_list(affiliations),
            "coauthors": rows_to_list(coauthors),
            "methods": rows_to_list(methods),
        }
'''

for line in lines:
    if line.startswith('@app.get("/api/scholars")'):
        in_scholars = True
        new_lines.append(new_scholars + "\n")
        continue
    elif line.startswith('@app.get("/api/scholars/{author_id}")'):
        if in_scholars: 
            in_scholars = False
        in_scholar_detail = True
        new_lines.append(new_scholar_detail + "\n")
        continue
    
    if in_scholars and line.startswith('@app.get'):
        in_scholars = False
    if in_scholar_detail and line.startswith('@app.get'):
        in_scholar_detail = False

    if not in_scholars and not in_scholar_detail:
        new_lines.append(line)

with open('d:/bau-research-engine/api/main.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("Replaced functions successfully!")
