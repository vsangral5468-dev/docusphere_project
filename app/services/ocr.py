import pytesseract
import docx
import openpyxl
from pypdf import PdfReader



def init_ocr(app):
    cmd = app.config.get("TESSERACT_CMD", "").strip()
    if cmd:
        pytesseract.pytesseract.tesseract_cmd = cmd

def extract_text_from_pdf(path):
    text = []
    try:
        reader = PdfReader(path)
        for page in reader.pages:
            text.append(page.extract_text() or "")
    except Exception as e:
        print(f"PDF extraction failed for {path}: {e}")
    return "\n".join(text)

def extract_text_from_docx(path):
    text = []
    try:
        doc = docx.Document(path)
        for para in doc.paragraphs:
            text.append(para.text)
    except Exception as e:
        print(f"DOCX extraction failed for {path}: {e}")
    return "\n".join(text)

def extract_text_from_xlsx(path):
    text = []
    try:
        wb = openpyxl.load_workbook(path, data_only=True)
        for sheet in wb.worksheets:
            for row in sheet.iter_rows(values_only=True):
                line = " ".join([str(cell) for cell in row if cell is not None])
                if line.strip():
                    text.append(line)
    except Exception as e:
        print(f"XLSX extraction failed for {path}: {e}")
    return "\n".join(text)
