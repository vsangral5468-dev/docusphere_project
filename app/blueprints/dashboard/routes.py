from flask import render_template, request, flash, current_app
from sqlalchemy import func, text
from . import dashboard_bp
from .. import login_required
from ...models import File
from ...extensions import db
import re

def _build_match_query(raw_q: str) -> str:
    """
    Convert user query into an FTS5 MATCH expression:
    - preserves quoted phrases ("a b")
    - if user typed wildcard '*' keep it
    - for a single short token (<4 chars) use prefix (token*)
    - otherwise transform tokens <4 -> token* and leave longer tokens as-is
    """
    q = (raw_q or "").strip()
    if not q:
        return ""
    if q.startswith('"') and q.endswith('"') and len(q) > 1:
        return q
    tokens = re.split(r'\s+', q)
    tokens = [re.sub(r'["\'`;]', '', t) for t in tokens if t.strip()]
    if any('*' in t for t in tokens):
        return ' '.join(tokens)
    if len(tokens) == 1 and len(tokens[0]) < 4:
        return tokens[0] + '*'
    out = []
    for t in tokens:
        if len(t) < 4:
            out.append(t + '*')
        else:
            out.append(t)
    return ' '.join(out)

@dashboard_bp.route('/dashboard')
@login_required
def dashboard():
    # --- Step 1: Get search and filter parameters ---
    q = request.args.get('q', '').strip()
    ft = request.args.get('filetype', 'All')
    pattern = "%" + "%".join(q.split()) + "%"

    # --- Step 2: Base query ---
    files_q = File.query
    if ft != 'All':
        files_q = files_q.filter_by(file_type=ft)

    # --- Step 3a: Filename matches ---
    filename_matches = []
    if q:
        filename_matches = (
            files_q
            .filter(File.filename.ilike(pattern))
            .order_by(File.timestamp.desc())
            .limit(100)
            .all()
        )

    # --- Step 3b: Content matches (FTS5) ---
    content_matches = []
    if q:
        try:
            match_q = _build_match_query(q)
            if not match_q:
                raise ValueError("Empty match query")

            sql = text("""
                SELECT file_id, filename, folder,
                       bm25(file_index) AS score,
                       snippet(file_index, 2, '<mark>', '</mark>') AS snippet
                FROM file_index
                WHERE file_index MATCH :q
                ORDER BY score ASC
                LIMIT 200
            """)
            rows = db.session.execute(sql, {"q": match_q}).fetchall()

            for r in rows:
                file_row = File.query.get(r.file_id)
                if file_row:
                    s = getattr(r, "snippet", None)
                    if not s:
                        txt = (getattr(r, "content", "") or "")[:300]
                        idx = txt.lower().find(q.lower())
                        if idx >= 0:
                            start = max(0, idx - 60)
                            end = min(len(txt), idx + len(q) + 60)
                            s = (("…" if start > 0 else "") + txt[start:end] +
                                 ("…" if end < len(txt) else ""))
                        else:
                            s = txt[:200] + ("…" if len(txt) > 200 else "")
                    file_row._fts_snippet = s
                    file_row._fts_score = getattr(r, "score", None)
                    content_matches.append(file_row)

            # Fallback if no rows
            if not rows:
                fallback_q = match_q
                if '*' not in fallback_q:
                    parts = fallback_q.split()
                    parts[-1] += '*'
                    fallback_q = ' '.join(parts)
                rows2 = db.session.execute(text("""
                    SELECT file_id, filename, folder,
                           snippet(file_index, 2, '<mark>', '</mark>', '…', 12) AS snippet
                    FROM file_index
                    WHERE file_index MATCH :q
                    LIMIT 200
                """), {"q": fallback_q}).fetchall()
                for r in rows2:
                    file_row = File.query.get(r.file_id)
                    if file_row:
                        file_row._fts_snippet = r.snippet
                        file_row._fts_score = None
                        content_matches.append(file_row)

        except Exception as e:
            current_app.logger.warning("FTS search failed; falling back to LIKE. Error: %s", e)
            content_matches = (
                files_q
                .filter(
                    File.extracted_text.ilike(pattern),
                    ~File.filename.ilike(pattern)
                )
                .order_by(File.timestamp.desc())
                .limit(200)
                .all()
            )

    # --- Step 4: Recent activity ---
    recent_activity = File.query.order_by(File.timestamp.desc()).limit(10).all()

    # --- Step 5: Stats ---
    stats = (
        File.query
        .with_entities(File.folder, File.pertain_to, func.count(File.id).label('count'))
        .group_by(File.folder, File.pertain_to)
        .all()
    )

    # --- Step 6: Render template ---
    return render_template(
        'dashboard.html',
        file_types=["All", "PDF", "DOC", "DOCX", "XLSX", "XLS", "CSV", "TXT"],
        q=q,
        filename_matches=filename_matches,
        content_matches=content_matches,
        recent_activity=recent_activity,
        stats=stats,
        filetype=ft
    )
