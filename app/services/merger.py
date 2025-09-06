from pypdf import PdfWriter
from docx import Document
import openpyxl
import os


# ------------------------
# Helper: delete temp files
# ------------------------
def cleanup_tmp_files(tmp_paths):
    for p in tmp_paths:
        try:
            if os.path.exists(p):
                os.remove(p)
        except Exception as e:
            print(f"Could not delete temp file {p}: {e}")


# ------------------------
# PDF Merge
# ------------------------
def merge_pdfs(target_path, tmp_paths, position="append"):
    merger = PdfWriter()

    if position == "prepend":
        for p in tmp_paths:
            merger.append(p)
        merger.append(target_path)
    else:  # append
        merger.append(target_path)
        for p in tmp_paths:
            merger.append(p)

    merger.write(target_path)
    merger.close()

    cleanup_tmp_files(tmp_paths)


# ------------------------
# DOCX Merge
# ------------------------
def merge_docx(target_path, tmp_paths, position="append"):
    target_doc = Document(target_path)

    if position == "prepend":
        for p in tmp_paths[::-1]:
            doc = Document(p)
            for elem in reversed(doc.element.body):
                target_doc.element.body.insert(0, elem)
    else:
        for p in tmp_paths:
            doc = Document(p)
            for elem in doc.element.body:
                target_doc.element.body.append(elem)

    target_doc.save(target_path)
    cleanup_tmp_files(tmp_paths)


# ------------------------
# XLSX Merge
# ------------------------
def merge_xlsx(target_path, tmp_paths, position="append", new_sheet=False):
    target_wb = openpyxl.load_workbook(target_path)
    target_ws = target_wb.active

    for p in tmp_paths:
        wb = openpyxl.load_workbook(p)
        ws = wb.active

        if new_sheet:
            new_ws = target_wb.create_sheet(title=f"Merged_{ws.title}")
            for row in ws.iter_rows(values_only=True):
                new_ws.append(row)
        elif position == "prepend":
            rows = list(ws.iter_rows(values_only=True))
            for row in reversed(rows):
                target_ws.insert_rows(1)
                for col, val in enumerate(row, start=1):
                    target_ws.cell(row=1, column=col, value=val)
        else:
            for row in ws.iter_rows(values_only=True):
                target_ws.append(row)

    target_wb.save(target_path)
    cleanup_tmp_files(tmp_paths)


# ------------------------
# TXT Merge
# ------------------------
def merge_txt(target_path, tmp_paths, position="append"):
    try:
        with open(target_path, "r", encoding="utf-8") as f:
            original = f.read()
    except FileNotFoundError:
        original = ""

    merged_content = ""
    for p in tmp_paths:
        with open(p, "r", encoding="utf-8") as f:
            merged_content += f.read() + "\n"

    if position == "prepend":
        final_text = merged_content + original
    else:
        final_text = original + merged_content

    with open(target_path, "w", encoding="utf-8") as f:
        f.write(final_text)

    cleanup_tmp_files(tmp_paths)
