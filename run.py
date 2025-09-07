from app import create_app

app = create_app()

if __name__ == "__main__":
    # For local development
    app.run(debug=True)
print(app.url_map)

# Function:
# Entry point for your Flask app.
# Calls create_app() → which builds your app with all blueprints (auth, dashboard, upload, etc.).
# Runs the server in debug mode.
# Prints all registered routes (very useful for debugging).
# Why created:
# Standard Flask app runner.
# Lets you start your web app locally.
# Lets you verify routes are correctly registered.
# Connected to:
# The entire app (app/__init__.py, blueprints, models, etc.).
# Summary of Links
# run.py → starts the app (main entry point).
# check_fts.py → read/debug what’s inside file_index.
# recreate_fts_with_prefix.py → rebuild the FTS index with prefix search enabled.
# repopulate_fts.py → refresh the FTS index contents without dropping/recreating.
