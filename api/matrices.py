import json
import sqlite3
import uuid
from typing import List, Literal
from fastapi import APIRouter, HTTPException, Depends, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from .db import get_db, rows_to_list, row_to_dict, DEFAULT_PROJECT_ID
from .auth import require_api_key
from .rate_limiter import limiter

router = APIRouter(prefix="/api", tags=["matrices_and_projects"])

class CreateProjectRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    research_topic: str = Field("Agriculture", max_length=200)

@router.get("/projects")
def get_projects():
    with get_db() as db:
        rows = db.execute("SELECT * FROM projects ORDER BY updated_at DESC").fetchall()
        return rows_to_list(rows)

@router.post("/projects", dependencies=[Depends(require_api_key)])
def create_project(req: CreateProjectRequest):
    title = req.title.strip()
    if not title:
        raise HTTPException(422, "Project title cannot be blank")
    p_id = str(uuid.uuid4())
    topic = req.research_topic.strip() or "General"
    with get_db() as db:
        db.execute("INSERT INTO projects (id, title, research_topic) VALUES (?, ?, ?)", (p_id, title, topic))
        db.commit()
    return {"id": p_id, "title": title, "research_topic": topic}

@router.get("/projects/{project_id}")
def get_project_detail(project_id: str):
    with get_db() as db:
        proj = db.execute("SELECT * FROM projects WHERE id=?", (project_id,)).fetchone()
        if not proj:
            raise HTTPException(404, f"Project '{project_id}' not found")
        d = row_to_dict(proj)
        d["matrices"] = rows_to_list(db.execute("SELECT * FROM matrices WHERE project_id=?", (project_id,)).fetchall())
        d["papers"] = rows_to_list(db.execute("SELECT p.* FROM library_papers lp JOIN papers p ON lp.paper_id = p.id WHERE lp.project_id=?", (project_id,)).fetchall())
        
        # Safe table check for notes
        notes_table_exists = db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='project_notes'").fetchone()
        if notes_table_exists:
            d["notes"] = rows_to_list(db.execute("SELECT * FROM project_notes WHERE project_id=? ORDER BY created_at DESC", (project_id,)).fetchall())
        else:
            d["notes"] = []
        return d

class AddNoteRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=20000)

@router.get("/projects/{project_id}/notes")
def get_project_notes(project_id: str):
    with get_db() as db:
        rows = db.execute("SELECT * FROM project_notes WHERE project_id=? ORDER BY created_at DESC", (project_id,)).fetchall()
        return rows_to_list(rows)

@router.post("/projects/{project_id}/notes", dependencies=[Depends(require_api_key)])
def add_project_note(project_id: str, req: AddNoteRequest):
    content = req.content.strip()
    if not content:
        raise HTTPException(422, "Note cannot be blank")
    note_id = str(uuid.uuid4())
    with get_db() as db:
        if not db.execute("SELECT 1 FROM projects WHERE id=?", (project_id,)).fetchone():
            raise HTTPException(404, "Project not found")
        db.execute("INSERT INTO project_notes (id, project_id, content) VALUES (?, ?, ?)", (note_id, project_id, content))
        db.execute("UPDATE projects SET updated_at = CURRENT_TIMESTAMP WHERE id = ?", (project_id,))
        db.commit()
        row = db.execute("SELECT * FROM project_notes WHERE id=?", (note_id,)).fetchone()
    return row_to_dict(row)

class AddPaperRequest(BaseModel):
    paper_id: str

@router.post("/projects/{project_id}/papers", dependencies=[Depends(require_api_key)])
def add_paper_to_project(project_id: str, req: AddPaperRequest):
    with get_db() as db:
        # Check if project exists
        proj = db.execute("SELECT id FROM projects WHERE id=?", (project_id,)).fetchone()
        if not proj:
            raise HTTPException(404, "Project not found")
        # Check if paper exists
        paper = db.execute("SELECT id FROM papers WHERE id=?", (req.paper_id,)).fetchone()
        if not paper:
            raise HTTPException(404, "Paper not found")
            
        try:
            db.execute("INSERT INTO library_papers (project_id, paper_id) VALUES (?, ?)", (project_id, req.paper_id))
            db.execute("UPDATE projects SET updated_at = CURRENT_TIMESTAMP WHERE id = ?", (project_id,))
            db.commit()
            already = False
        except sqlite3.IntegrityError:
            already = True  # Already linked to this project
    return {"status": "success", "project_id": project_id, "paper_id": req.paper_id, "already_saved": already}

class CreateMatrixRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    project_id: str = DEFAULT_PROJECT_ID

@router.post("/matrices", dependencies=[Depends(require_api_key)])
def create_matrix(req: CreateMatrixRequest):
    matrix_id = str(uuid.uuid4())
    project_id = (req.project_id or "").strip() or DEFAULT_PROJECT_ID
    with get_db() as db:
        if project_id == DEFAULT_PROJECT_ID:
            db.execute("INSERT OR IGNORE INTO projects (id, title, research_topic) VALUES (?, ?, ?)", (DEFAULT_PROJECT_ID, "Default Project", "General"))
        elif not db.execute("SELECT 1 FROM projects WHERE id=?", (project_id,)).fetchone():
            raise HTTPException(404, "Project not found")
        db.execute("INSERT INTO matrices (id, project_id, title) VALUES (?, ?, ?)", (matrix_id, project_id, req.title.strip()))
        db.commit()
    return {"matrix_id": matrix_id, "title": req.title}

@router.get("/matrices/{matrix_id}")
def get_matrix(matrix_id: str):
    """Load a saved evidence matrix: its columns, papers and extracted cells."""
    with get_db() as db:
        m = db.execute("SELECT * FROM matrices WHERE id=?", (matrix_id,)).fetchone()
        if not m:
            raise HTTPException(404, "Matrix not found")
        d = row_to_dict(m)
        d["columns"] = rows_to_list(db.execute(
            "SELECT id, column_name, column_order FROM matrix_columns WHERE matrix_id=? "
            "ORDER BY COALESCE(column_order, 999), rowid", (matrix_id,)
        ).fetchall())
        # Latest extraction per (paper, column) wins if a paper was re-extracted.
        d["cells"] = rows_to_list(db.execute("""
            SELECT mc.paper_id, col.column_name, mc.extracted_value, mc.supporting_evidence, mc.confidence, mc.is_verified
            FROM matrix_cells mc
            JOIN matrix_columns col ON col.id = mc.column_id
            WHERE mc.matrix_id = ?
              AND mc.rowid = (SELECT MAX(m2.rowid) FROM matrix_cells m2
                              WHERE m2.matrix_id = mc.matrix_id AND m2.paper_id = mc.paper_id AND m2.column_id = mc.column_id)
        """, (matrix_id,)).fetchall())
        paper_ids = sorted({c["paper_id"] for c in d["cells"]})
        if paper_ids:
            ph = ",".join("?" * len(paper_ids))
            d["papers"] = rows_to_list(db.execute(
                f"SELECT id, title, year, journal, citations FROM papers WHERE id IN ({ph})", paper_ids
            ).fetchall())
        else:
            d["papers"] = []
        return d


class ExtractMatrixRequest(BaseModel):
    matrix_id: str = Field(..., min_length=1)
    paper_ids: List[str] = Field(..., min_length=1, max_length=25)
    columns: List[str] = Field(..., min_length=1, max_length=12)

@router.post("/extract", dependencies=[Depends(require_api_key)])
def extract_matrix(req: ExtractMatrixRequest, request: Request):
    limiter.check(request, "extract", max_requests=10, window_seconds=60)
    columns = [c.strip() for c in req.columns if c and c.strip()][:12]
    if not columns:
        raise HTTPException(422, "At least one non-blank column is required")
    req.columns = columns
    with get_db() as db:
        if not db.execute("SELECT 1 FROM matrices WHERE id=?", (req.matrix_id,)).fetchone():
            raise HTTPException(404, "Matrix not found — create it first via POST /api/matrices")

    def generate():
        try:
            with get_db() as db:
                # 1. Fetch Papers
                placeholders = ",".join("?" for _ in req.paper_ids)
                sql = f"SELECT id, title, summary, findings, methodology FROM papers WHERE id IN ({placeholders})"
                papers = rows_to_list(db.execute(sql, req.paper_ids).fetchall())
            
            if not papers:
                yield f"data: {json.dumps({'type': 'error', 'data': 'No valid papers found'})}\n\n"
                return
                
            yield f"data: {json.dumps({'type': 'status', 'data': f'Loaded {len(papers)} papers for extraction...'})}\n\n"
            
            # 2. Extract Data using Gemini / configured LLM
            from engine.gemini_client import GeminiClient
            client = GeminiClient()
            
            system_prompt = (
                "You are an expert Agricultural Research Intelligence Analyst. "
                "You will extract specific structured evidence from a given research paper based on requested columns. "
                "For each column, extract the value, provide a direct quote or rationale as supporting_evidence, and assign a confidence level (High, Moderate, Low). "
                "Respond ONLY with a valid JSON object in this format: "
                "{\"cells\": [{\"column_name\": \"...\", \"extracted_value\": \"...\", \"supporting_evidence\": \"...\", \"confidence\": \"...\"}]}"
            )
            
            for p in papers:
                title = p.get('title', 'Unknown')
                yield f"data: {json.dumps({'type': 'status', 'data': f'Extracting from {title}...'})}\n\n"
                
                user_prompt = f"Paper Title: {p.get('title')}\nSummary: {p.get('summary')}\nMethodology: {p.get('methodology')}\nFindings: {p.get('findings')}\n\nRequested Columns to Extract: {', '.join(req.columns)}"
                
                try:
                    result_json = client.analyze(system_prompt, user_prompt, response_format="application/json")
                    result_data = json.loads(result_json)
                    
                    cells = result_data.get("cells", [])
                    
                    # Save to DB
                    with get_db() as db:
                        for cell in cells:
                            col_name = (cell.get("column_name") or "").strip()
                            if not col_name:
                                continue
                            
                            # Clean Upsert for column
                            col_row = db.execute(
                                "SELECT id FROM matrix_columns WHERE matrix_id=? AND LOWER(column_name)=LOWER(?)",
                                (req.matrix_id, col_name)
                            ).fetchone()
                            if col_row:
                                col_id = col_row[0]
                            else:
                                col_id = str(uuid.uuid4())
                                db.execute(
                                    "INSERT INTO matrix_columns (id, matrix_id, column_name) VALUES (?, ?, ?)",
                                    (col_id, req.matrix_id, col_name)
                                )
                            
                            cell_id = str(uuid.uuid4())
                            db.execute(
                                "INSERT INTO matrix_cells (id, matrix_id, paper_id, column_id, extracted_value, supporting_evidence, confidence) VALUES (?, ?, ?, ?, ?, ?, ?)",
                                (
                                    cell_id, 
                                    req.matrix_id, 
                                    p["id"], 
                                    col_id, 
                                    cell.get("extracted_value") or "", 
                                    cell.get("supporting_evidence") or "", 
                                    cell.get("confidence") or "Moderate"
                                )
                            )
                        db.commit()
                    
                    yield f"data: {json.dumps({'type': 'paper_extracted', 'paper_id': p['id'], 'cells': cells})}\n\n"
                    
                except GeneratorExit:
                    return
                except Exception as e:
                    yield f"data: {json.dumps({'type': 'error', 'paper_id': p['id'], 'data': str(e)})}\n\n"
            
            yield f"data: {json.dumps({'type': 'done'})}\n\n"
        except GeneratorExit:
            return

    return StreamingResponse(generate(), media_type="text/event-stream")

class AskPaperRequest(BaseModel):
    paper_id: str = Field(..., min_length=1)
    question: str = Field(..., min_length=1, max_length=2000)
    language: Literal["en", "bn"] = "en"

@router.post("/papers/ask", dependencies=[Depends(require_api_key)])
def ask_paper(req: AskPaperRequest, request: Request):
    limiter.check(request, "ask_paper", max_requests=15, window_seconds=60)
    with get_db() as db:
        paper = db.execute("SELECT id, title, summary, findings, methodology FROM papers WHERE id=?", (req.paper_id,)).fetchone()
        if not paper:
            raise HTTPException(404, "Paper not found")
        
        p = row_to_dict(paper)
    
    from engine.gemini_client import GeminiClient
    client = GeminiClient()
    
    system_prompt = (
        "You are an expert Agricultural Research Intelligence Analyst. "
        "You are answering a user's question strictly based on the provided paper context. "
        "Do not invent information outside of the provided context. "
        f"You must answer in {'Bengali' if req.language == 'bn' else 'English'}."
    )
    
    user_prompt = f"Paper Title: {p.get('title')}\nSummary: {p.get('summary')}\nMethodology: {p.get('methodology')}\nFindings: {p.get('findings')}\n\nUser Question: {req.question}"
    
    try:
        # Use stream=False for simplicity, or stream=True if we want to stream
        result = client.analyze(system_prompt, user_prompt)
        return {"answer": result}
    except Exception as e:
        raise HTTPException(500, str(e))
