"""Cloud Function behind a Google Sheet menu. Entry point: run."""
import hmac
import json
import os
import zipfile

import functions_framework

from utils.emailer import send_email

ZIP_PATH = "/tmp/export.zip"
SOURCE_DIR = os.path.dirname(os.path.abspath(__file__))


def make_zip(path=ZIP_PATH):
    """Zip the function's own source files and return their names."""
    names = []
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for folder, dirs, files in os.walk(SOURCE_DIR):
            dirs[:] = [d for d in dirs if not d.startswith((".", "__"))]
            for name in sorted(files):
                if name.startswith("."):
                    continue  # never export .env or other hidden files
                full = os.path.join(folder, name)
                rel = os.path.relpath(full, SOURCE_DIR)
                archive.write(full, rel)
                names.append(rel)
    return names


def reply(data, status=200):
    return json.dumps(data), status, {"Content-Type": "application/json"}


@functions_framework.http
def run(request):
    secret = os.environ.get("SHARED_SECRET", "")
    given = request.headers.get("X-Shared-Secret", "")
    if not secret or not hmac.compare_digest(secret.encode(), given.encode()):
        return reply({"error": "missing or wrong X-Shared-Secret header"}, 401)

    body = request.get_json(silent=True) or {}
    command = str(body.get("command", "")).strip()

    if command == "make_zip":
        return reply({"status": "ok", "action": "make_zip", "files": make_zip()})
    if command.startswith("email "):
        recipient = command.split(" ", 1)[1].strip()
        make_zip()
        send_email(recipient, attachment_path=ZIP_PATH)
        return reply({"status": "ok", "action": "email", "to": recipient})
    return reply({"echo": command})
