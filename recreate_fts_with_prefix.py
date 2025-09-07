# docusphere_project/recreate_fts_with_prefix.py

from app import create_app
from app.extensions import db
from app.models import File
from sqlalchemy import text

app = create_app()

with app.app_context():
    # --- Step 1: Drop old FTS table ---
    try:
        db.session.execute(text("DROP TABLE IF EXISTS file_index"))
        db.session.commit()
        print("Old FTS table dropped.")
    except Exception as e:
        print("Drop failed:", e)
        db.session.rollback()

    # --- Step 2: Create new FTS table with tags ---
    try:
        db.session.execute(text(
            """
            CREATE VIRTUAL TABLE file_index USING fts5(
                filename, 
                folder, 
                content, 
                tags,
                file_id UNINDEXED, 
                tokenize = 'unicode61', 
                prefix = '2 3 4'
            )
            """
        ))
        db.session.commit()
        print("FTS table recreated with tags + prefix indexing.")
    except Exception as e:
        print("Create failed:", e)
        db.session.rollback()
        raise

    # --- Step 3: Populate FTS from existing File rows ---
    for f in File.query:
        try:
            db.session.execute(text(
                """
                INSERT INTO file_index(rowid, filename, folder, content, tags, file_id)
                VALUES (:rid, :filename, :folder, :content, :tags, :file_id)
                """
            ), {
                "rid": f.id,
                "filename": f.filename,
                "folder": f.folder,
                "content": f.extracted_text or "",
                "tags": f.tags or "",
                "file_id": f.id
            })
        except Exception as e:
            print("Insert failed for", f.filename, e)

    db.session.commit()
    print("FTS index populated with existing files (including tags).")

  
#   Function:
# Drops and recreates the FTS index.
# Adds prefix indexing (so searching with 2–4 character prefixes works better, e.g., doc*).
# Repopulates the index from the files table.
# Why created:
# To fix or reset your search index whenever schema/logic changes.
# To enable smart partial matching (token* searches).
# Connected to:
# models.File (pulls all rows from there).
# Search feature (dashboard/routes.py) since it queries file_index.
