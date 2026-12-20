import os, shutil, tempfile
from pathlib import Path
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.background import BackgroundTask
from app.converters import SUPPORTED, convert

MAX_MB = int(os.getenv("MAX_MB", "20"))
MAGIC = {"pdf": b"%PDF", "docx": b"PK", "xlsx": b"PK"}
app = FastAPI(docs_url=None, redoc_url=None)

def err(msg, code): return JSONResponse({"detail": msg}, status_code=code)

@app.get("/health")
def health(): return {"ok": True}

@app.post("/api/convert")
async def api_convert(file: UploadFile = File(...), target: str = Form(...)):
    name = Path(file.filename or "file").name
    src = Path(name).suffix.lower().lstrip(".")
    if (src, target) not in SUPPORTED:
        return err("Unsupported file type or conversion.", 400)
    work = Path(tempfile.mkdtemp())          # private temp folder, deleted after every request
    clean = lambda: shutil.rmtree(work, ignore_errors=True)
    try:
        inp, size = work / f"input.{src}", 0
        with open(inp, "wb") as f:
            while chunk := await file.read(1 << 20):
                size += len(chunk)
                if size > MAX_MB * 1048576:
                    clean(); return err(f"File is too large (max {MAX_MB} MB).", 413)
                f.write(chunk)
        if not inp.read_bytes()[:4].startswith(MAGIC[src]):
            clean(); return err(f"This doesn't look like a real .{src} file.", 400)
        out = await run_in_threadpool(convert, inp, src, target, work)
        return FileResponse(out, filename=f"{Path(name).stem}.{target}", background=BackgroundTask(clean))
    except Exception:
        clean(); return err("Sorry, this file could not be converted. It may be damaged, password-protected, or scanned.", 422)

app.mount("/", StaticFiles(directory=Path(__file__).parent.parent / "static", html=True), name="static")
