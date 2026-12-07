import re

with open('api/main.py', 'r') as f:
    content = f.read()

new_api = """@app.get("/api/business")
def business(
    q: str = Query(""),
    feasibility: str = Query(""),
    opp_type: str = Query(""),
    impact: str = Query(""),
    topic: str = Query(""),
    year_min: int = Query(None),
    year_max: int = Query(None),
    sort: str = Query("relevance"),
    dir: str = Query("desc"),
    page: int = Query(1, ge=1),
    limit: int = Query(50, le=200)
):
    offset = (page - 1) * limit
    with get_db() as db:
        where_clauses = [
            "(? = '' OR co.feasibility = ?)",
            "(? = '' OR co.type = ?)",
            "(? = '' OR co.impact = ?)"
        ]
        params = [feasibility, feasibility, opp_type, opp_type, impact, impact]

        paper_filters = []
        paper_params = []
        if topic:
            paper_filters.append("p.topic_slug = ?")
            paper_params.append(topic)
        if year_min is not None:
            paper_filters.append("p.year >= ?")
            paper_params.append(year_min)
        if year_max is not None:
            paper_filters.append("p.year <= ?")
            paper_params.append(year_max)

        if paper_filters:
            where_clauses.append(f'''
                EXISTS (
                    SELECT 1 FROM commercialization_opp_papers cop
                    JOIN papers p ON cop.paper_id = p.id
                    WHERE cop.opp_id = co.id AND {" AND ".join(paper_filters)}
                )
            ''')
            params.extend(paper_params)

        if q.strip():
            where_clauses.append("(co.idea LIKE ? OR co.revenue_model LIKE ? OR EXISTS (SELECT 1 FROM commercialization_opp_papers cop2 JOIN papers p2 ON cop2.paper_id = p2.id WHERE cop2.opp_id = co.id AND p2.title LIKE ?))")
            q_like = f"%{q.strip()}%"
            params.extend([q_like, q_like, q_like])

        where_sql = " AND ".join(where_clauses)
        
        sort_col_map = {
            "feasibility": "co.feasibility = 'High'",
            "impact": "co.impact = 'High'",
            "papers": "paper_count",
            "relevance": "co.id"
        }
        sort_col = sort_col_map.get(sort.lower(), "co.id")
        sort_dir = "ASC" if dir.lower() == "asc" else "DESC"
        if sort.lower() == "relevance" and sort_dir == "DESC":
             order_by = "co.feasibility = 'High' DESC, co.impact = 'High' DESC"
        else:
             order_by = f"{sort_col} {sort_dir}"

        rows = db.execute(f'''
            SELECT co.id, co.type, co.idea, co.target_customers,
                   co.revenue_model, co.feasibility, co.impact, co.tech_stack,
                   (SELECT COUNT(*) FROM commercialization_opp_papers cop3 WHERE cop3.opp_id = co.id) as paper_count
            FROM commercialization_opps co
            WHERE {where_sql}
            ORDER BY {order_by}
            LIMIT ? OFFSET ?
        ''', (*params, limit, offset)).fetchall()

        total = db.execute(f'''
            SELECT COUNT(*) FROM commercialization_opps co
            WHERE {where_sql}
        ''', params).fetchone()[0]

        type_counts = db.execute(f'''
            SELECT co.type, COUNT(*) as count FROM commercialization_opps co
            WHERE {where_sql} AND co.type != '' 
            GROUP BY co.type ORDER BY count DESC
        ''', params).fetchall()

        impact_counts = db.execute(f'''
            SELECT co.impact, COUNT(*) as count FROM commercialization_opps co
            WHERE {where_sql} AND co.impact != '' 
            GROUP BY co.impact ORDER BY count DESC
        ''', params).fetchall()

        feasibility_counts = db.execute(f'''
            SELECT co.feasibility, COUNT(*) as count FROM commercialization_opps co
            WHERE {where_sql} AND co.feasibility != '' 
            GROUP BY co.feasibility ORDER BY count DESC
        ''', params).fetchall()

        return {
            "total": total,
            "total_pages": (total + limit - 1) // limit,
            "current_page": page,
            "results": rows_to_list(rows),
            "type_counts": rows_to_list(type_counts),
            "impact_counts": rows_to_list(impact_counts),
            "feasibility_counts": rows_to_list(feasibility_counts),
        }


@app.get("/api/business/{opp_id}")
def business_detail(opp_id: int):
    with get_db() as db:
        opp = db.execute('''
            SELECT co.id, co.type, co.idea, co.target_customers,
                   co.revenue_model, co.feasibility, co.impact, co.tech_stack
            FROM commercialization_opps co
            WHERE co.id = ?
        ''', (opp_id,)).fetchone()
        
        if not opp:
            raise HTTPException(404, "Commercialization opportunity not found")
            
        d = row_to_dict(opp)
        
        papers = db.execute('''
            SELECT p.id as paper_id, p.title as paper_title, p.summary as paper_summary,
                   p.year as paper_year, p.citations as paper_citations, p.journal as paper_journal,
                   p.doi as paper_doi, p.research_to_product_pathway, p.bangladesh_context,
                   p.topic_slug, t.name as topic_name
            FROM commercialization_opp_papers cop
            JOIN papers p ON cop.paper_id = p.id
            LEFT JOIN topics t ON p.topic_slug = t.slug
            WHERE cop.opp_id = ?
        ''', (opp_id,)).fetchall()
        
        d["papers"] = rows_to_list(papers)
        
        paper_ids = [p["paper_id"] for p in d["papers"]]
        if paper_ids:
            placeholders = ",".join("?" for _ in paper_ids)
            related_paper_opps = db.execute(f'''
                SELECT DISTINCT co.id, co.type, co.idea, co.feasibility, co.impact
                FROM commercialization_opps co
                JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
                WHERE cop.paper_id IN ({placeholders}) AND co.id != ?
                LIMIT 5
            ''', (*paper_ids, opp_id)).fetchall()
            d["related_paper_opps"] = rows_to_list(related_paper_opps)
        else:
            d["related_paper_opps"] = []

        topic_slugs = list(set([p["topic_slug"] for p in d["papers"] if p["topic_slug"]]))
        if topic_slugs:
            t_placeholders = ",".join("?" for _ in topic_slugs)
            related_topic_opps = db.execute(f'''
                SELECT DISTINCT co.id, co.type, co.idea, co.feasibility, co.impact
                FROM commercialization_opps co
                JOIN commercialization_opp_papers cop ON co.id = cop.opp_id
                JOIN papers p ON cop.paper_id = p.id
                WHERE p.topic_slug IN ({t_placeholders}) AND co.id != ?
                LIMIT 5
            ''', (*topic_slugs, opp_id)).fetchall()
            d["related_topic_opps"] = rows_to_list(related_topic_opps)
        else:
            d["related_topic_opps"] = []
            
        return d"""

pattern = r'@app\.get\("/api/business"\).*?def business_detail\(opp_id: int\):.*?return d'
content = re.sub(pattern, new_api, content, flags=re.DOTALL)

with open('api/main.py', 'w') as f:
    f.write(content)
print("Updated api/main.py!")
