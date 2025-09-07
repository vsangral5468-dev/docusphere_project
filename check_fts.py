from app import create_app
from app.extensions import db
from sqlalchemy import text

app = create_app()
with app.app_context():
    rows = db.session.execute(text(
        "SELECT rowid, filename, folder, length(content) as clen, substr(content,1,100) as sample FROM file_index LIMIT 5"
    )).fetchall()
    for r in rows:
        # Access by column name
        print({
            "rowid": r.rowid,
            "filename": r.filename,
            "folder": r.folder,
            "clen": r.clen,
            "sample": r.sample
        })
# Function
# This is a debugging script.
# It checks if your FTS5 index table (file_index) is working and populated.
# It prints the first 5 rows (rowid, filename, folder, content length, content sample).
# Why created:
# To verify the FTS index after uploads/rebuilds.
# Helps ensure that search will work (because FTS relies on file_index).
# Connected to:
# Your search logic in dashboard/routes.py, which queries file_index for matches.
