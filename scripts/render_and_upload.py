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

def find_file(candidates, glob_patterns=()):
    for name in candidates:
        if name and Path(name).exists():
            return Path(name)
    for pat in glob_patterns:
        matches = sorted(Path(".").glob(pat))
        if matches:
            return matches[0]
    return None

def get_youtube_service():
    cfg = json.loads(Path("config.json").read_text(encoding="utf-8")) if Path("config.json").exists() else {}
    token_path = find_file(
        [os.getenv("YOUTUBE_TOKEN_FILE"), cfg.get("youtube_token_file"), "token.json", "youtube_token.json"],
        ["*token*.json"],
    ) or Path("token.json")
    secret_path = find_file(
        [os.getenv("YOUTUBE_CLIENT_SECRET_FILE"), cfg.get("youtube_client_secret_file"), "client_secrets.json", "client_secret.json"],
        ["*secret*.json"],
    )

    creds = Credentials.from_authorized_user_file(str(token_path), SCOPES) if token_path.exists() else None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not secret_path:
                raise FileNotFoundError("YouTube client_secret*.json not found in ~/animation_videos")
            creds = InstalledAppFlow.from_client_secrets_file(str(secret_path), SCOPES).run_local_server(port=0)
        token_path.write_text(creds.to_json(), encoding="utf-8")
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
        print("Usage: python scripts/render_and_upload.py <manifest.json> [--render-only] [--private]")
        sys.exit(1)
    manifest_file = Path(sys.argv[1])
    data = json.loads(manifest_file.read_text(encoding="utf-8"))
    mp4_file = Path("out") / f"{data['id']}.mp4"
    render_short(manifest_file, mp4_file)
    if "--render-only" not in sys.argv:
        upload_to_youtube(mp4_file, data, privacy="private" if "--private" in sys.argv else "public")
