"""All conversions. LibreOffice handles Word/Excel -> PDF (best fidelity);
Python libraries handle the rest."""
import re, subprocess
from pathlib import Path

SUPPORTED = {("pdf","docx"),("pdf","xlsx"),("docx","pdf"),("docx","xlsx"),("xlsx","pdf"),("xlsx","docx")}

def _sheet_name(s, used):
    base = re.sub(r"[\\/*?:\[\]]", " ", s).strip()[:28] or "Sheet"
    name, i = base, 2
    while name in used:
        name = f"{base[:25]} {i}"; i += 1
    used.add(name); return name

def _lo_pdf(inp: Path, out: Path):
    subprocess.run(["soffice","--headless","--norestore",f"-env:UserInstallation=file://{out/'lo'}",
                    "--convert-to","pdf","--outdir",str(out),str(inp)],
                   check=True, timeout=120, capture_output=True)
    return out / f"{inp.stem}.pdf"

def _pdf_docx(inp, out):
    from pdf2docx import Converter
    dest = out / "result.docx"
    cv = Converter(str(inp))
    try: cv.convert(str(dest))
    finally: cv.close()
    return dest

def _pdf_xlsx(inp, out):
    import pdfplumber
    from openpyxl import Workbook
    wb, used, found = Workbook(), set(), False
    wb.remove(wb.active)
    with pdfplumber.open(str(inp)) as pdf:
        for p, page in enumerate(pdf.pages, 1):
            for t, tbl in enumerate(page.extract_tables(), 1):
                found = True
                ws = wb.create_sheet(_sheet_name(f"P{p} T{t}", used))
                for row in tbl: ws.append([c if c is not None else "" for c in row])
        if not found:  # no tables: fall back to text, one line per row
            ws = wb.create_sheet("Text")
            for page in pdf.pages:
                for line in (page.extract_text() or "").splitlines(): ws.append([line])
    if not wb.sheetnames: wb.create_sheet("Empty")
    dest = out / "result.xlsx"; wb.save(dest); return dest

def _xlsx_docx(inp, out):
    from openpyxl import load_workbook
    from docx import Document
    wb, doc = load_workbook(str(inp), data_only=True), Document()
    for ws in wb.worksheets:
        doc.add_heading(ws.title, level=2)
        rows = [r for r in ws.iter_rows(values_only=True) if any(c is not None for c in r)]
        if not rows: doc.add_paragraph("(empty sheet)"); continue
        n = max(len(r) for r in rows)
        t = doc.add_table(rows=0, cols=n); t.style = "Table Grid"
        for r in rows:
            cells = t.add_row().cells
            for i, v in enumerate(r): cells[i].text = "" if v is None else str(v)
    dest = out / "result.docx"; doc.save(dest); return dest

def _docx_xlsx(inp, out):
    from docx import Document
    from openpyxl import Workbook
    doc, wb, used = Document(str(inp)), Workbook(), set()
    wb.remove(wb.active)
    for i, t in enumerate(doc.tables, 1):
        ws = wb.create_sheet(_sheet_name(f"Table {i}", used))
        for r in t.rows: ws.append([c.text for c in r.cells])
    if not doc.tables:
        ws = wb.create_sheet("Text")
        for p in doc.paragraphs:
            if p.text.strip(): ws.append([p.text])
    if not wb.sheetnames: wb.create_sheet("Empty")
    dest = out / "result.xlsx"; wb.save(dest); return dest

def convert(inp: Path, src: str, target: str, out: Path) -> Path:
    if target == "pdf": return _lo_pdf(inp, out)
    return {("pdf","docx"):_pdf_docx,("pdf","xlsx"):_pdf_xlsx,
            ("xlsx","docx"):_xlsx_docx,("docx","xlsx"):_docx_xlsx}[(src,target)](inp, out)
