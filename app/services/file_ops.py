import os
import os
import shutil


# PDF merging (pypdf)
def merge_pdfs(target_path, src_paths, position='append'):
    try:
        from pypdf import PdfMerger
    except Exception:
        # fallback to PyPDF2 if pypdf not present
        from PyPDF2 import PdfFileMerger as PdfMerger

    merger = PdfMerger()
    tmp_out = target_path + ".tmp"

    # If target exists, we either prepend or append
    if os.path.exists(target_path):
        if position == 'prepend':
            # add sources first, then existing
            for p in src_paths:
                merger.append(p)
            merger.append(target_path)
        else:  # append
            merger.append(target_path)
            for p in src_paths:
                merger.append(p)
    else:
        # target doesn't exist, just merge sources into target
        for p in src_paths:
            merger.append(p)

    # write to temporary file and atomically replace
    with open(tmp_out, "wb") as f:
        merger.write(f)
    merger.close()
    os.replace(tmp_out, target_path)
    return True

# DOCX merging (python-docx)
def merge_docx(target_path, src_paths, position='append'):
    try:
        from docx import Document
    except Exception as e:
        raise

    # If target exists and position == append -> add docs into it
    if os.path.exists(target_path):
        target_doc = Document(target_path)
        if position == 'prepend':
            # create new doc, add sources then old target content
            new = Document()
            for sp in src_paths:
                sdoc = Document(sp)
                for p in sdoc.paragraphs:
                    new.add_paragraph(p.text)
            for p in target_doc.paragraphs:
                new.add_paragraph(p.text)
            new.save(target_path)
        else:
            # append each source's paragraphs to target
            for sp in src_paths:
                sdoc = Document(sp)
                for p in sdoc.paragraphs:
                    target_doc.add_paragraph(p.text)
            target_doc.save(target_path)
    else:
        # create new doc from sources
        new = Document()
        for sp in src_paths:
            sdoc = Document(sp)
            for p in sdoc.paragraphs:
                new.add_paragraph(p.text)
        new.save(target_path)

    return True

# XLSX merging (openpyxl)
def merge_xlsx(target_path, src_paths, position='append', new_sheet=False):
    try:
        import openpyxl
    except Exception as e:
        raise

    if os.path.exists(target_path):
        wb_target = openpyxl.load_workbook(target_path)
    else:
        wb_target = openpyxl.Workbook()
        # remove default sheet if empty
        if len(wb_target.sheetnames) == 1 and wb_target.active.max_row == 1 and wb_target.active.max_column == 1 and not wb_target.active.cell(1,1).value:
            wb_target.remove(wb_target.active)

    for sp in src_paths:
        wb_src = openpyxl.load_workbook(sp)
        for sname in wb_src.sheetnames:
            ws_src = wb_src[sname]
            if new_sheet:
                # create new sheet with unique name
                new_name = sname
                idx = 1
                while new_name in wb_target.sheetnames:
                    new_name = f"{sname}_{idx}"
                    idx += 1
                ws_t = wb_target.create_sheet(new_name)
                for row in ws_src.iter_rows(values_only=True):
                    ws_t.append(list(row))
            else:
                # append onto first sheet (or named sheet if present)
                target_sheet_name = wb_target.sheetnames[0] if wb_target.sheetnames else None
                if not target_sheet_name:
                    ws_t = wb_target.create_sheet(sname)
                else:
                    ws_t = wb_target[target_sheet_name]
                for row in ws_src.iter_rows(values_only=True):
                    ws_t.append(list(row))

    wb_target.save(target_path)
    return True

# Extraction helpers - ensure they read merged files fully:
def extract_text_from_docx(path):
    try:
        from docx import Document
    except Exception:
        return ""
    doc = Document(path)
    parts = []
    for p in doc.paragraphs:
        parts.append(p.text)
    # also try tables
    for table in doc.tables:
        for row in table.rows:
            parts.append(" ".join([cell.text for cell in row.cells]))
    return "\n".join(parts)

def extract_text_from_xlsx(path):
    try:
        import openpyxl
    except Exception:
        return ""
    wb = openpyxl.load_workbook(path, data_only=True)
    parts = []
    for sname in wb.sheetnames:
        ws = wb[sname]
        for row in ws.iter_rows(values_only=True):
            # join non-None values as text
            parts.append(" ".join([str(cell) for cell in row if cell is not None]))
    return "\n".join(parts)