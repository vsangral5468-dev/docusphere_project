import os
from app import create_app, db

# Path to your DB (instance/data.db)
DB_PATH = os.path.join("instance", "data.db")

def reset_database():
    # Delete old DB file if exists
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print("✅ Old database removed.")
    else:
        print("ℹ️ No existing database found, creating fresh one.")

    # Recreate app + DB
    app = create_app()
    with app.app_context():
        db.create_all()
        print("✅ New database created with all tables.")

if __name__ == "__main__":
    reset_database()
    print("Database reset complete.")
