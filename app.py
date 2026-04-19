"""FastAPI server for clean-bg-studio — drag-drop cream-canvas product photo tool."""
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import Response, FileResponse
from fastapi.staticfiles import StaticFiles
from core import process_image

app = FastAPI(title="clean-bg-studio")
STATIC = Path(__file__).parent / "static"


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/api/process")
async def process(file: UploadFile = File(...)):
    data = await file.read()
    if not data:
        raise HTTPException(400, "empty upload")
    try:
        out = process_image(data)
    except Exception as e:
        raise HTTPException(500, f"processing failed: {e}")
    return Response(content=out, media_type="image/jpeg")


@app.get("/")
def root():
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
