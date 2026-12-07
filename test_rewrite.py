import sys

with open('d:/bau-research-engine/api/main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
in_scholars = False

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
        inst_cte = ""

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

for i, line in enumerate(lines):
    if line.startswith('@app.get("/api/scholars")'):
        in_scholars = True
        new_lines.append(new_scholars + "\n")
        continue
    elif line.startswith('@app.get("/api/scholars/{author_id}")'):
        in_scholars = False
        new_lines.append(line)
        continue
    
    if not in_scholars:
        new_lines.append(line)

with open('d:/bau-research-engine/api/main.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("Rewrite applied!")
