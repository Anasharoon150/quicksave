import os, re, uuid, shutil, mimetypes
from pathlib import Path
from urllib.parse import urlparse
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, HttpUrl
import yt_dlp

ROOT = Path(__file__).parent
DOWNLOADS = ROOT / "downloads"
DOWNLOADS.mkdir(exist_ok=True)
MAX_AGE_HOURS = int(os.getenv("FILE_RETENTION_HOURS", "6"))
ALLOWED_HOSTS = {"pinterest.com", "www.pinterest.com", "pin.it"}
app = FastAPI(title="QuickSave", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

class FetchRequest(BaseModel):
    url: str

def validate_pin_url(raw: str) -> str:
    raw = raw.strip()
    try:
        p = urlparse(raw)
    except Exception:
        raise HTTPException(400, "Please enter a valid Pinterest link.")
    host = (p.hostname or "").lower()
    if p.scheme not in ("http", "https") or host not in ALLOWED_HOSTS:
        raise HTTPException(400, "Only Pinterest links (pinterest.com or pin.it) are supported.")
    return raw

def safe_filename(name: str) -> str:
    name = re.sub(r"[^A-Za-z0-9._ -]", "_", name).strip(" .")
    return (name[:100] or "pinterest-media")

@app.get("/", response_class=HTMLResponse)
async def home():
    return (ROOT / "static" / "index.html").read_text(encoding="utf-8")

@app.post("/api/fetch")
async def fetch(req: FetchRequest):
    url = validate_pin_url(req.url)
    job = uuid.uuid4().hex
    out = DOWNLOADS / job
    out.mkdir()
    opts = {
        "outtmpl": str(out / "%(title).100B-%(id)s.%(ext)s"),
        "format": "best",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "restrictfilenames": True,
        "writethumbnail": False,
        "ignoreerrors": False,
        "socket_timeout": 25,
        "retries": 2,
        "max_filesize": 300 * 1024 * 1024,
    }
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
        if not info:
            raise RuntimeError("No media was returned.")
        candidates = [p for p in out.iterdir() if p.is_file() and not p.name.endswith((".part", ".ytdl"))]
        if not candidates:
            raise RuntimeError("The extractor did not produce a downloadable file.")
        # Return the largest completed media file (skip metadata sidecars).
        candidates = [p for p in candidates if p.suffix.lower() not in {".json", ".jpg", ".jpeg", ".png", ".webp", ".vtt"}]
        if not candidates:
            raise RuntimeError("No video or image file was found for this Pin.")
        target = max(candidates, key=lambda p: p.stat().st_size)
        ext = target.suffix.lower()
        if ext not in {".mp4", ".webm", ".mov", ".m4v", ".jpg", ".jpeg", ".png", ".webp", ".gif"}:
            raise RuntimeError(f"Unsupported media format: {ext}")
        token = uuid.uuid4().hex
        final_name = safe_filename(target.stem) + ext
        # Keep token in server-side mapping to avoid exposing arbitrary file paths.
        DESTS[token] = target
        return {"ok": True, "token": token, "filename": final_name, "kind": "image" if ext in {".jpg",".jpeg",".png",".webp",".gif"} else "video"}
    except Exception as e:
        shutil.rmtree(out, ignore_errors=True)
        msg = str(e)
        if "Unsupported URL" in msg or "No suitable extractor" in msg:
            msg = "This Pin could not be extracted. Try a public Pin with an accessible video or image."
        raise HTTPException(422, msg[:400])

DESTS = {}

@app.get("/api/download/{token}")
async def download(token: str):
    path = DESTS.get(token)
    if not path or not path.exists():
        raise HTTPException(404, "Download expired. Share the Pin again.")
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    name = safe_filename(path.name)
    return FileResponse(path, media_type=mime, filename=name)

@app.get("/health")
async def health():
    return {"status": "ok"}
