"""
Your PC talks to the Render server: make a voice, upload a video. Standard library only.

  python render_client.py voice "नमस्ते दोस्तों!" out.wav [male|female|<voice name>]
  python render_client.py upload video.mp4 info.json        info.json = {"title", "description", "tags", "privacy", "category",
                                                                       "account": "riddlespixo"}   (or "accounts": ["pixelkatha3d", "riddlespixo"],
                                                                       or "account": "all" = every connected channel)
  python render_client.py channels                           every channel the server can upload to
  python render_client.py social                             every Instagram account / Facebook Page on the server
  python render_client.py social instagram riddlespixo video.mp4 info.json
                                                             info.json = {"title", "description", "hashtags": [..],
                                                                          "video_type": "auto",  (auto|short|long)
                                                                          "cover": "cover.jpg"}  (optional thumbnail, JPG 9:16)

Server: Google Cloud Run (default below). Another server: env YT_SERVER, e.g. the old Render one
  set YT_SERVER=https://youtube-mcp-5wk1.onrender.com
If the Cloud Run service is private, your  gcloud auth login  is used automatically.
API key: env API_KEY, or the file apikey.txt next to this script, or ~/.youtube-mcp/api_key.txt.
No YouTube token or Sarvam key is needed on the PC.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SERVER = os.environ.get("YT_SERVER", "https://autimate-mcp-559325411060.asia-south1.run.app").rstrip("/")


def api_key() -> str:
    key = os.environ.get("API_KEY")
    for f in (Path(__file__).with_name("apikey.txt"), Path.home() / ".youtube-mcp" / "api_key.txt"):
        if not key and f.exists():
            key = f.read_text().strip()
    if not key:
        raise RuntimeError("No API key: put it in apikey.txt next to render_client.py")
    return key


_GOOGLE_TOKEN = ""
_PRIVATE = None     # Cloud Run: None = not checked yet


def is_private() -> bool:
    """A private Cloud Run service answers 403 before our code runs; a public one answers /health."""
    global _PRIVATE
    if _PRIVATE is None:
        try:
            urllib.request.urlopen(SERVER + "/health", timeout=120).close()
            _PRIVATE = False
        except urllib.error.HTTPError as e:
            _PRIVATE = e.code in (401, 403)
    return _PRIVATE


def auth_headers() -> dict:
    """Public server: the API key. Private Google Cloud Run: your gcloud login + the API key."""
    global _GOOGLE_TOKEN
    if ".run.app" not in SERVER or not is_private():
        return {"Authorization": f"Bearer {api_key()}"}
    if not _GOOGLE_TOKEN:
        import shutil
        import subprocess
        gcloud = shutil.which("gcloud")
        if not gcloud:
            raise RuntimeError("Cloud Run is private: install gcloud and run  gcloud auth login")
        _GOOGLE_TOKEN = subprocess.run([gcloud, "auth", "print-identity-token"], capture_output=True,
                                       text=True, check=True).stdout.strip()
    return {"Authorization": f"Bearer {_GOOGLE_TOKEN}", "X-API-Key": api_key()}


def _post(path: str, data, content_type: str, length: int | None = None) -> bytes:
    headers = {**auth_headers(), "Content-Type": content_type}
    if length is not None:
        headers["Content-Length"] = str(length)
    req = urllib.request.Request(SERVER + path, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=900) as r:   # long: the free server may need ~1 min to wake up
            return r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Server error {e.code}: {e.read().decode(errors='replace')[:300]}") from None


def voice(text: str, speaker: str = "male", pace: float = 1.0) -> bytes:
    """Text -> WAV bytes (Sarvam AI on the server)."""
    body = json.dumps({"text": text, "speaker": speaker, "pace": pace}).encode()
    return _post("/voice", body, "application/json")


def channels() -> dict:
    """{account: {ok, title, subscribers, videos}} for every channel the server has a token for."""
    req = urllib.request.Request(SERVER + "/channels", headers=auth_headers())
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Server error {e.code}: {e.read().decode(errors='replace')[:300]}") from None


def upload(video: str, title: str, description: str = "", tags=(), privacy: str = "private",
           category: str = "22", account: str = "", cover: str = "") -> dict:
    """Send an MP4 (and optional JPG cover) to the server, which uploads it to one YouTube channel and deletes it."""
    query = urllib.parse.urlencode({"title": title, "description": description,
                                    "tags": ",".join(tags), "privacy": privacy,
                                    "category": category, "account": account,
                                    "cover": send_cover(cover) if cover else ""})
    size = os.path.getsize(video)
    with open(video, "rb") as f:
        return json.loads(_post(f"/upload?{query}", f, "video/mp4", size))


def social_list() -> dict:
    """Every Instagram account and Facebook Page on the server, and whether its token works."""
    req = urllib.request.Request(SERVER + "/social", headers=auth_headers())
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Server error {e.code}: {e.read().decode(errors='replace')[:300]}") from None


def send_cover(image: str) -> str:
    """Send a JPG cover (thumbnail) to the server first; returns its cover_id (kept 1 hour)."""
    data = Path(image).read_bytes()
    return json.loads(_post("/cover", data, "image/jpeg", len(data)))["cover_id"]


def social_upload(platform: str, name: str, video: str, info: dict) -> dict:
    """Send an MP4 (and its cover) to the server, which posts it on one Instagram account / Facebook Page."""
    cover_id = send_cover(info["cover"]) if info.get("cover") else ""
    query = urllib.parse.urlencode({"title": info.get("title", ""), "description": info.get("description", ""),
                                    "hashtags": ",".join(info.get("hashtags", [])),
                                    "video_type": info.get("video_type", "auto"), "cover": cover_id})
    with open(video, "rb") as f:
        return json.loads(_post(f"/social/{platform}/{name}?{query}", f, "video/mp4", os.path.getsize(video)))


def accounts_of(info: dict) -> list[str]:
    """Channels named in an info.json: "accounts": [..], or "account": "x" / "all"."""
    names = info.get("accounts") or [info.get("account") or ""]
    if names == [""]:
        raise RuntimeError('info.json needs "account": "pixelkatha3d" / "riddlespixo" / "scielifeindia" / "all"')
    if isinstance(names, str):
        names = [names]
    if "all" in names:   # every channel once
        seen, names = set(), []
        for account, c in channels().items():
            if c.get("ok") and c["title"] not in seen:
                seen.add(c["title"])
                names.append(account)
    return names


def upload_info(video: str, info: dict) -> dict:
    """Upload one MP4 to every channel in info.json. One channel -> its result; several -> {ok, results}."""
    results = {}
    for account in accounts_of(info):
        try:
            results[account] = upload(video, info["title"], info.get("description", ""), info.get("tags", []),
                                      info.get("privacy", "private"), str(info.get("category", "22")), account,
                                      info.get("cover", ""))
        except Exception as e:
            results[account] = {"ok": False, "error": str(e)}
    if len(results) == 1:
        return {**next(iter(results.values())), "account": next(iter(results))}
    return {"ok": all(r.get("ok") for r in results.values()), "results": results}


def main() -> None:
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "voice":
        Path(a[2]).write_bytes(voice(a[1], a[3] if len(a) > 3 else "male"))
        print(f"saved {a[2]}")
    elif len(a) == 3 and a[0] == "upload":
        info = json.loads(Path(a[2]).read_text(encoding="utf-8"))
        print(json.dumps(upload_info(a[1], info), ensure_ascii=False))
    elif a == ["social"]:
        print(json.dumps(social_list(), ensure_ascii=False, indent=2))
    elif len(a) == 5 and a[0] == "social":
        info = json.loads(Path(a[4]).read_text(encoding="utf-8"))
        print(json.dumps(social_upload(a[1], a[2], a[3], info), ensure_ascii=False))
    elif a == ["channels"]:
        print(json.dumps(channels(), ensure_ascii=False, indent=2))
    else:
        print(__doc__)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except Exception as e:      # show the reason as JSON, not a long Python traceback
        print(json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False))
        sys.exit(1)
