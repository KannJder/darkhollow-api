from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import yt_dlp
import urllib.request

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"status": "DarkHollow Extractor Online"}

@app.get("/extract")
@app.post("/extract")
async def extract_media(url: str = ""):
    if not url:
        raise HTTPException(status_code=400, detail="URL kosong")
    target_url = url
    if "/share/" in target_url or "vt.tiktok.com" in target_url:
        try:
            req = urllib.request.Request(
                target_url,
                headers={"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)"}
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                target_url = resp.geturl().split("?")[0]
        except Exception:
            pass

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "format": "best[ext=mp4]/best",
        "noplaylist": True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(target_url, download=False)
            if "entries" in info:
                info = info["entries"][0]
            media_url = info.get("url")
            if media_url:
                return {"url": media_url, "title": info.get("title", "Media"), "resolvedUrl": target_url}
            raise HTTPException(status_code=422, detail="Video tidak ditemukan")
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))
      
