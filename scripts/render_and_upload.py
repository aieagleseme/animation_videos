import json
import os
import subprocess
import sys
from pathlib import Path
from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

load_dotenv()
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def inspect_json_files():
    cfg = json.loads(Path("config.json").read_text(encoding="utf-8")) if Path("config.json").exists() else {}
    secret_file = None
    token_file = None

    candidates = []
    for key in ["YOUTUBE_CLIENT_SECRET_FILE", "YOUTUBE_TOKEN_FILE", "CLIENT_SECRETS_FILE", "TOKEN_FILE"]:
        val = os.getenv(key)
        if val and Path(val).exists():
            candidates.append(Path(val))
    for key in ["youtube_client_secret_file", "youtube_token_file", "client_secrets_file", "token_file"]:
        val = cfg.get(key)
        if val and Path(val).exists():
            candidates.append(Path(val))
    for p in sorted(Path(".").glob("*.json")):
        if p.name not in {"package.json", "package-lock.json", "tsconfig.json", "config.json"}:
            candidates.append(p)

    seen = set()
    for p in candidates:
        rp = p.resolve()
        if rp in seen:
            continue
        seen.add(rp)
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(data, dict):
            if "installed" in data or "web" in data:
                if secret_file is None:
                    secret_file = p
            elif "refresh_token" in data or "token" in data or "access_token" in data:
                if token_file is None:
                    token_file = p
    return secret_file, token_file

def get_youtube_service():
    secret_path, token_path = inspect_json_files()
    client_info = {}
    if secret_path and secret_path.exists():
        raw_secret = json.loads(secret_path.read_text(encoding="utf-8"))
        client_info = raw_secret.get("installed") or raw_secret.get("web") or {}

    creds = None
    if token_path and token_path.exists():
        token_data = json.loads(token_path.read_text(encoding="utf-8"))
        if "token" not in token_data and "access_token" in token_data:
            token_data["token"] = token_data["access_token"]
        if client_info:
            token_data.setdefault("client_id", client_info.get("client_id"))
            token_data.setdefault("client_secret", client_info.get("client_secret"))
            token_data.setdefault("token_uri", client_info.get("token_uri", "https://oauth2.googleapis.com/token"))
        if all(token_data.get(k) for k in ("client_id", "client_secret", "refresh_token")):
            creds = Credentials.from_authorized_user_info(token_data, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not secret_path or not secret_path.exists():
                raise FileNotFoundError("No OAuth client_secret JSON (with 'installed' or 'web') found in ~/animation_videos")
            creds = InstalledAppFlow.from_client_secrets_file(str(secret_path), SCOPES).run_local_server(port=0)
        save_target = token_path or Path("token.json")
        save_target.write_text(creds.to_json(), encoding="utf-8")

    return build("youtube", "v3", credentials=creds)

def render_short(manifest_path: Path, output_mp4: Path):
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
    props_arg = json.dumps({"manifest": manifest_data}, ensure_ascii=False)
    subprocess.run(
        ["npx", "remotion", "render", "src/index.ts", "TamilAnimatedShort", str(output_mp4), f"--props={props_arg}", "--codec=h264", "--crf=18", "--pixel-format=yuv420p"],
        check=True,
    )
    print(f"Rendered 1080x1920 60fps Short -> {output_mp4}")

def upload_to_youtube(video_path: Path, manifest_data: dict, privacy: str = "public"):
    youtube = get_youtube_service()
    title = manifest_data["youtubeTitle"]
    if "#shorts" not in title.lower():
        title = f"{title} #shorts"
    body = {
        "snippet": {"title": title[:100], "description": manifest_data.get("youtubeDescription", ""), "tags": manifest_data.get("youtubeTags", ["shorts", "tamil"]), "categoryId": "27"},
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False},
    }
    media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Upload progress: {int(status.progress() * 100)}%")
    print(f"Published YouTube Short -> https://youtube.com/shorts/{response['id']}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/render_and_upload.py <manifest.json> [--render-only] [--upload-only] [--private]")
        sys.exit(1)
    manifest_file = Path(sys.argv[1])
    data = json.loads(manifest_file.read_text(encoding="utf-8"))
    mp4_file = Path("out") / f"{data['id']}.mp4"
    if "--upload-only" not in sys.argv:
        render_short(manifest_file, mp4_file)
    if "--render-only" not in sys.argv:
        upload_to_youtube(mp4_file, data, privacy="private" if "--private" in sys.argv else "public")
