from app import create_app
from app.extensions import db
from app.models import File
from sqlalchemy import text

app = create_app()
with app.app_context():
    # Clear index (safer to drop all and recreate if needed)
    db.session.execute(text("DELETE FROM file_index"))
    db.session.commit()

    for f in File.query:
        db.session.execute(text(
            "INSERT INTO file_index(rowid, filename, folder, content, file_id) "
            "VALUES (:rid, :filename, :folder, :content, :file_id)"
        ), {
            "rid": f.id,
            "filename": f.filename,
            "folder": f.folder,
            "content": f.extracted_text or "",
            "file_id": f.id
        })
    db.session.commit()
    print("Repopulated FTS index.")

# Function:
# Clears the FTS index (DELETE FROM file_index).
# Repopulates it with all current File records.
# Why created:
# Faster than full recreation if the schema didn’t change.
# Good for refreshing index after a batch of new uploads.
# Connected to:
# File model (same as above).
# Ensures FTS index stays in sync with the files table
