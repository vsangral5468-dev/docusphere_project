from flask import Blueprint, render_template, request, redirect, flash, current_app
from werkzeug.utils import secure_filename
from sqlalchemy import text
import os
from . import upload_bp
from ...extensions import db
from ...models import File
from ...services.ocr import (
    extract_text_from_pdf,
    extract_text_from_docx,
    extract_text_from_xlsx,
)
from ...services.merger import (
    merge_pdfs,
    merge_docx,
    merge_xlsx,
    merge_txt,  # ✅ added
)


# --------------------------
# Upload + Merge Route
# --------------------------
@upload_bp.route("/", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        folder = request.form.get("folder")
        file_type = request.form.get("file_type")
        pertain_to = request.form.get("pertain_to")
        mode = request.form.get("mode", "upload")   # upload or merge
        tags = request.form.get("tags", "").strip()

        # Ensure folder exists
        target_folder = os.path.join(current_app.config["UPLOAD_ROOT"], folder)
        os.makedirs(target_folder, exist_ok=True)

        files = request.files.getlist("files")
        if not files or files[0].filename == "":
            flash("No files selected.")
            return redirect("/upload")

        # --------------------------
        # MERGE MODE
        # --------------------------
        if mode == "merge":
            target_name = request.form.get("target_file")
            merge_position = request.form.get("merge_position", "append")

            if not target_name:
                flash("No target file selected for merging.")
                return redirect("/upload")

            target_path = os.path.join(target_folder, target_name)

            # Save uploads temporarily
            tmp_paths = []
            for f in files:
                tmp_name = secure_filename(f.filename)
                tmp_path = os.path.join(target_folder, tmp_name)
                f.save(tmp_path)
                tmp_paths.append(tmp_path)

            try:
                if file_type == "PDF":
                    merge_pdfs(target_path, tmp_paths, position=merge_position)
                    new_text = extract_text_from_pdf(target_path)
                elif file_type in ("DOC", "DOCX"):
                    merge_docx(target_path, tmp_paths, position=merge_position)
                    new_text = extract_text_from_docx(target_path)
                elif file_type in ("XLSX", "XLS"):
                    new_sheet = (merge_position == "new_sheet")
                    merge_xlsx(target_path, tmp_paths, position=merge_position, new_sheet=new_sheet)
                    new_text = extract_text_from_xlsx(target_path)
                elif file_type == "TXT":
                    merge_txt(target_path, tmp_paths, position=merge_position)  # ✅ added
                    with open(target_path, "r", encoding="utf-8") as txtfile:
                        new_text = txtfile.read()
                else:
                    flash("Merge supported only for PDF, DOC/DOCX, XLSX, TXT.")
                    return redirect("/upload")
            except Exception as e:
                flash(f"Merge failed: {e}")
                return redirect("/upload")

            # Update DB
            target_file_row = File.query.filter_by(folder=folder, filename=target_name).first()
            if not target_file_row:
                # create if not exists
                target_file_row = File(
                    filename=target_name,
                    folder=folder,
                    file_type=file_type,
                    pertain_to=pertain_to,
                    extracted_text=new_text,
                    tags=tags,
                )
                db.session.add(target_file_row)
                db.session.flush()
            else:
                target_file_row.extracted_text = new_text
                if tags:
                    target_file_row.tags = tags

            db.session.commit()

            # Update FTS
            _update_fts(target_file_row)

            # Cleanup temp files
            for p in tmp_paths:
                try:
                    os.remove(p)
                except Exception:
                    pass

            flash(f"Merged into {target_name} successfully.")
            return redirect("/upload")

        # --------------------------
        # NORMAL UPLOAD MODE
        # --------------------------
        for f in files:
            filename = secure_filename(f.filename)
            save_path = os.path.join(target_folder, filename)
            f.save(save_path)

            # Extract text
            if file_type == "PDF":
                extracted_text = extract_text_from_pdf(save_path)
            elif file_type in ("DOC", "DOCX"):
                extracted_text = extract_text_from_docx(save_path)
            elif file_type in ("XLSX", "XLS"):
                extracted_text = extract_text_from_xlsx(save_path)
            elif file_type == "CSV":
                try:
                    with open(save_path, "r", encoding="utf-8") as csvfile:
                        extracted_text = csvfile.read()
                except Exception as e:
                    extracted_text = ""
                    current_app.logger.warning("CSV read failed for %s: %s", filename, e)
            elif file_type == "TXT":
                try:
                    with open(save_path, "r", encoding="utf-8") as txtfile:
                        extracted_text = txtfile.read()
                except Exception as e:
                    extracted_text = ""
                    current_app.logger.warning("TXT read failed for %s: %s", filename, e)
            else:
                extracted_text = ""

            # Add DB row
            file_row = File(
                filename=filename,
                folder=folder,
                file_type=file_type,
                pertain_to=pertain_to,
                extracted_text=extracted_text,
                tags=tags,
            )
            db.session.add(file_row)
            db.session.flush()

            # Update FTS
            _update_fts(file_row)

        db.session.commit()
        flash("Files uploaded successfully.")
        return redirect("/upload")

    # --------------------------
    # GET: Render page
    # --------------------------
    upload_root = current_app.config.get("UPLOAD_ROOT", "uploads")

    try:
        folders = [f for f in os.listdir(upload_root) if os.path.isdir(os.path.join(upload_root, f))]
    except FileNotFoundError:
        folders = []

    files_by_folder = {}
    files_tags = {}  # ✅ new: store tags per file
    for folder in folders:
        folder_path = os.path.join(upload_root, folder)
        try:
            files_by_folder[folder] = [
                f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))
            ]
            # look up tags from DB
            db_files = File.query.filter_by(folder=folder).all()
            for f in db_files:
                files_tags[f"{folder}/{f.filename}"] = f.tags or ""  # << this is the line
        except FileNotFoundError:
            files_by_folder[folder] = []

    file_types = ["PDF", "DOC", "DOCX", "XLSX", "XLS", "CSV", "TXT"]

    return render_template(
        "upload.html",
        files_by_folder=files_by_folder,
        folders=folders,
        file_types=file_types,
        files_tags=files_tags,  # ✅ pass tags to template
    )


# --------------------------
# Helper: FTS update
# --------------------------
def _update_fts(file_row):
    """Insert or replace row in file_index FTS table."""
    try:
        db.session.execute(text("DELETE FROM file_index WHERE rowid = :rid"), {"rid": file_row.id})
        db.session.execute(
            text(
                "INSERT INTO file_index(rowid, filename, folder, content, tags, file_id) "
                "VALUES (:rid, :filename, :folder, :content, :tags, :file_id)"
            ),
            {
                "rid": file_row.id,
                "filename": file_row.filename,
                "folder": file_row.folder,
                "content": file_row.extracted_text or "",
                "tags": file_row.tags or "",
                "file_id": file_row.id,
            },
        )
        db.session.commit()
    except Exception as e:
        current_app.logger.warning("FTS update failed for %s: %s", file_row.filename, e)
