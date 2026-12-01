import ipaddress
import os
import shutil
import tempfile
from urllib.parse import urlparse

from flask import Flask, jsonify, render_template, request, send_file

from app.service.downloader import Downloader
from app.service.socialnetworkdetector import detectar_red_social

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


def validate_public_url(raw_url):
    if not raw_url or len(raw_url) > 4096:
        raise ValueError("Introduce un enlace válido.")
    parsed = urlparse(raw_url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Solo se aceptan enlaces HTTP o HTTPS.")
    host = parsed.hostname.rstrip(".").lower()
    if host in {"localhost", "localhost.localdomain"} or host.endswith(".localhost") or host.endswith(".local"):
        raise ValueError("Los enlaces a direcciones locales no están permitidos.")
    try:
        address = ipaddress.ip_address(host)
        if not address.is_global:
            raise ValueError("Los enlaces a direcciones privadas no están permitidos.")
    except ValueError as exc:
        if "privadas" in str(exc):
            raise
    return parsed.geturl()


@app.post("/descargar")
def descargar():
    url = None
    work_dir = tempfile.mkdtemp(prefix="avd-", dir="/tmp")
    try:
        url = validate_public_url(request.form.get("url", "").strip())
        social = detectar_red_social(url)
        downloader = Downloader(url, social, output_path=work_dir)
        file_path = downloader.download()

        response = send_file(
            file_path,
            as_attachment=True,
            download_name=os.path.basename(file_path),
            conditional=False,
        )
        # Clean up only after the response stream has closed. No background
        # thread or sleep is used (those are unreliable in serverless runtimes).
        response.call_on_close(lambda: shutil.rmtree(work_dir, ignore_errors=True))
        return response
    except ValueError as exc:
        shutil.rmtree(work_dir, ignore_errors=True)
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        app.logger.exception("Video download failed")
        shutil.rmtree(work_dir, ignore_errors=True)
        return jsonify({"error": "No se pudo descargar este video. Comprueba el enlace e inténtalo de nuevo."}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)
