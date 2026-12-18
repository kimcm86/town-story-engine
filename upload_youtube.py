"""Upload a finished video to YouTube Shorts, only after the user has approved it.

One-time setup (plain-words guide: YOUTUBE_SETUP.md):
    python upload_youtube.py login                 opens the browser once; saves youtube_token.json

For every video, in this order:
    python upload_youtube.py prepare <name> --title "..." --description "..." --tags "a,b,c" [--kids]
                                                   writes bounce/clips/<name>/upload.json (approved: false)
    python upload_youtube.py show <name>           what will be uploaded (show this to the user)
    python upload_youtube.py approve <name>        ONLY after the user said yes in the chat
    python upload_youtube.py send <name>           uploads (refuses unless approved); saves the video link

Options for prepare: --privacy private|unlisted|public (default private), --publish-at 2026-12-24T09:00:00+09:00
(scheduled: uploads private and YouTube makes it public at that time), --kids (made for kids: required by law for
videos aimed at children), --file (default out.mp4).

Note: until Google reviews your project ("audit"), YouTube keeps every video uploaded through the API private.
Then you press "public" yourself in YouTube Studio (one click), or ask Google for the audit (YOUTUBE_SETUP.md).
"""
import argparse
import datetime
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CLIPS = os.path.join(ROOT, "bounce", "clips")
SECRET = os.path.join(ROOT, "client_secret.json")
TOKEN = os.path.join(ROOT, "youtube_token.json")
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly"]
CATEGORY = {"film": "1", "comedy": "23", "entertainment": "24", "education": "27", "gaming": "20"}


def need_libs():
    try:
        import googleapiclient  # noqa: F401
        import google_auth_oauthlib  # noqa: F401
    except ImportError:
        print("installing the Google upload helpers (one time)...")
        subprocess.run([sys.executable, "-m", "pip", "install", "google-api-python-client", "google-auth-oauthlib"],
                       check=True)


def credentials(interactive=False):
    need_libs()
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    creds = Credentials.from_authorized_user_file(TOKEN, SCOPES) if os.path.exists(TOKEN) else None
    if creds and creds.valid:
        return creds
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    elif interactive:
        if not os.path.exists(SECRET):
            sys.exit("client_secret.json is missing. Follow YOUTUBE_SETUP.md step 1-4, then put the downloaded file "
                     "in this folder named client_secret.json.")
        from google_auth_oauthlib.flow import InstalledAppFlow
        creds = InstalledAppFlow.from_client_secrets_file(SECRET, SCOPES).run_local_server(port=0)
    else:
        sys.exit("Not signed in to YouTube yet. Run:  python upload_youtube.py login")
    with open(TOKEN, "w") as f:
        f.write(creds.to_json())
    return creds


def meta_path(name):
    d = os.path.join(CLIPS, name)
    if not os.path.isdir(d):
        sys.exit("No video called %r in bounce/clips." % name)
    return os.path.join(d, "upload.json")


def load(name):
    p = meta_path(name)
    if not os.path.exists(p):
        sys.exit("Nothing prepared yet. Run:  python upload_youtube.py prepare %s --title ..." % name)
    return json.load(open(p, encoding="utf8"))


def save(name, m):
    json.dump(m, open(meta_path(name), "w", encoding="utf8"), indent=2, ensure_ascii=False)


def probe(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
                              "-of", "json", path], capture_output=True, text=True, check=True).stdout
        j = json.loads(out)
        v = next(s for s in j["streams"] if s["codec_type"] == "video")
        return v["width"], v["height"], float(j["format"]["duration"]), any(s["codec_type"] == "audio" for s in j["streams"])
    except Exception:
        return None


def cmd_login(a):
    creds = credentials(interactive=True)
    need_libs()
    from googleapiclient.discovery import build
    ch = build("youtube", "v3", credentials=creds).channels().list(part="snippet", mine=True).execute()
    items = ch.get("items", [])
    print("Signed in. Channel: %s" % (items[0]["snippet"]["title"] if items else "(no channel found on this account)"))


def cmd_prepare(a):
    f = os.path.join(CLIPS, a.name, a.file)
    if not os.path.exists(f):
        sys.exit("There is no %s yet. Make the video first (python make_video.py final %s)." % (a.file, a.name))
    desc = a.description or ""
    if "#shorts" not in desc.lower():
        desc = (desc + "\n\n#Shorts").strip()
    m = dict(file=a.file, title=a.title[:100], description=desc[:5000],
             tags=[t.strip() for t in (a.tags or "").split(",") if t.strip()],
             category=CATEGORY.get(a.category, a.category), privacy=a.privacy, publish_at=a.publish_at,
             made_for_kids=a.kids, approved=False, approved_at=None, video_id=None)
    if a.publish_at:
        m["privacy"] = "private"            # YouTube publishes a scheduled video itself at publish_at
    save(a.name, m)
    cmd_show(a)


def cmd_show(a):
    m = load(a.name)
    f = os.path.join(CLIPS, a.name, m["file"])
    p = probe(f)
    print("video:        %s" % f)
    if p:
        w, h, dur, audio = p
        print("              %dx%d, %.1f s, %s" % (w, h, dur, "with sound" if audio else "NO SOUND"))
        if (w, h) != (1080, 1920):
            print("              WARNING: not full quality 1080x1920 (run: python make_video.py final %s)" % a.name)
        if dur > 180:
            print("              WARNING: longer than 3 minutes, YouTube will not treat it as a Short")
    print("title:        %s" % m["title"])
    print("description:  %s" % m["description"].replace("\n", "\n              "))
    print("tags:         %s" % ", ".join(m["tags"]))
    print("privacy:      %s%s" % (m["privacy"], ("  (goes public at %s)" % m["publish_at"]) if m["publish_at"] else ""))
    print("made for kids: %s" % ("yes" if m["made_for_kids"] else "no"))
    print("approved:     %s" % ("yes, %s" % m["approved_at"] if m["approved"] else "NO (ask the user first)"))
    if m.get("video_id"):
        print("uploaded:     https://youtube.com/shorts/%s" % m["video_id"])


def cmd_approve(a):
    m = load(a.name)
    m["approved"] = True
    m["approved_at"] = datetime.datetime.now().isoformat(timespec="seconds")
    save(a.name, m)
    print("approved for upload: %s" % m["title"])


def cmd_send(a):
    m = load(a.name)
    if not m.get("approved"):
        sys.exit("Not approved. Show the user  python upload_youtube.py show %s  and ask first." % a.name)
    if m.get("video_id") and not a.again:
        sys.exit("Already uploaded: https://youtube.com/shorts/%s  (use --again to upload a second copy)" % m["video_id"])
    f = os.path.join(CLIPS, a.name, m["file"])
    creds = credentials()
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    yt = build("youtube", "v3", credentials=creds)
    status = dict(privacyStatus=m["privacy"], selfDeclaredMadeForKids=bool(m["made_for_kids"]))
    if m.get("publish_at"):
        status["publishAt"] = m["publish_at"]
    body = dict(snippet=dict(title=m["title"], description=m["description"], tags=m["tags"],
                             categoryId=m["category"]), status=status)
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(f, chunksize=8 * 1024 * 1024, resumable=True))
    resp = None
    while resp is None:
        st, resp = req.next_chunk()
        if st:
            print("  uploading... %d%%" % int(st.progress() * 100))
    m["video_id"] = resp["id"]
    m["uploaded_at"] = datetime.datetime.now().isoformat(timespec="seconds")
    m["approved"] = False                    # one approval = one upload
    save(a.name, m)
    print("UPLOADED: https://youtube.com/shorts/%s  (status: %s)" % (resp["id"], resp["status"]["privacyStatus"]))


def main():
    ap = argparse.ArgumentParser(description="Upload to YouTube Shorts after the user approves (YOUTUBE_SETUP.md)")
    ap.add_argument("cmd", choices=["login", "prepare", "show", "approve", "send"])
    ap.add_argument("name", nargs="?")
    ap.add_argument("--title")
    ap.add_argument("--description")
    ap.add_argument("--tags")
    ap.add_argument("--category", default="entertainment", help="film, comedy, entertainment, education, gaming or an id")
    ap.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    ap.add_argument("--publish-at", default=None)
    ap.add_argument("--kids", action="store_true", help="made for kids (children are the audience)")
    ap.add_argument("--file", default="out.mp4")
    ap.add_argument("--again", action="store_true")
    a = ap.parse_args()
    if a.cmd == "login":
        return cmd_login(a)
    if not a.name:
        ap.error("give the video's name")
    if a.cmd == "prepare" and not a.title:
        ap.error("prepare needs --title")
    dict(prepare=cmd_prepare, show=cmd_show, approve=cmd_approve, send=cmd_send)[a.cmd](a)


if __name__ == "__main__":
    main()
