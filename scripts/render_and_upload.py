import json
import os
import pickle
import subprocess
import sys
from pathlib import Path
from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

load_dotenv(dotenv_path=Path(".env"), override=True)
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def flatten_dict(d, out=None):
    if out is None:
        out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            if isinstance(v, (str, int, float)):
                out[k.lower()] = str(v)
            elif isinstance(v, dict):
                flatten_dict(v, out)
    return out

def first_value(mapping, keys):
    for k in keys:
        val = mapping.get(k.lower())
        if val and str(val).strip():
            return str(val).strip()
    return None

def get_youtube_service():
    cfg = json.loads(Path("config.json").read_text(encoding="utf-8")) if Path("config.json").exists() else {}
    merged = flatten_dict(cfg)
    for k, v in os.environ.items():
        merged[k.lower()] = v

    cid = first_value(merged, ["youtube_client_id", "yt_client_id", "google_client_id", "client_id"])
    csec = first_value(merged, ["youtube_client_secret", "yt_client_secret", "google_client_secret", "client_secret"])
    rtok = first_value(merged, ["youtube_refresh_token", "yt_refresh_token", "google_refresh_token", "refresh_token"])

    token_save_path = Path("credentials/token.json")
    token_save_path.parent.mkdir(parents=True, exist_ok=True)

    if cid and csec and rtok:
        creds = Credentials(
            token=first_value(merged, ["youtube_access_token", "yt_access_token", "access_token"]),
            refresh_token=rtok,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=cid,
            client_secret=csec,
            scopes=SCOPES,
        )
        if not creds.valid and creds.refresh_token:
            creds.refresh(Request())
        token_save_path.write_text(creds.to_json(), encoding="utf-8")
        return build("youtube", "v3", credentials=creds)

    for folder in [Path("credentials"), Path(".")]:
        if not folder.exists():
            continue
        for p in sorted(folder.glob("*.pickle")):
            try:
                creds = pickle.loads(p.read_bytes())
                if creds and getattr(creds, "refresh_token", None):
                    if not creds.valid:
                        creds.refresh(Request())
                    token_save_path.write_text(creds.to_json(), encoding="utf-8")
                    return build("youtube", "v3", credentials=creds)
            except Exception:
                pass

    secret_file = None
    token_file = None
    json_candidates = []
    for folder in [Path("credentials"), Path(".")]:
        if folder.exists():
            for p in sorted(folder.glob("*.json")):
                if p.name not in {"package.json", "package-lock.json", "tsconfig.json", "config.json"}:
                    json_candidates.append(p)

    for p in json_candidates:
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(data, dict):
            if ("installed" in data or "web" in data) and secret_file is None:
                secret_file = p
            elif ("refresh_token" in data or "token" in data or "access_token" in data) and token_file is None:
                token_file = p

    client_info = {}
    if secret_file and secret_file.exists():
        raw_secret = json.loads(secret_file.read_text(encoding="utf-8"))
        client_info = raw_secret.get("installed") or raw_secret.get("web") or {}

    creds = None
    if token_file and token_file.exists():
        token_data = json.loads(token_file.read_text(encoding="utf-8"))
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
            if not secret_file or not secret_file.exists():
                raise FileNotFoundError(
                    "Add YouTube credentials to ~/animation_videos/.env (YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN) "
                    "or place client_secret.json inside ~/animation_videos/credentials/"
                )
            creds = InstalledAppFlow.from_client_secrets_file(str(secret_file), SCOPES).run_local_server(port=0)
        token_save_path.write_text(creds.to_json(), encoding="utf-8")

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
