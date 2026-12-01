import os
import yt_dlp
from app.config.ydl_config import YDL_OPTS, YDL_OPTS_TIKTOK


class Downloader:
    def __init__(self, url, social, output_path=None):
        self.url = url
        self.social = social
        self.output_path = output_path or os.environ.get("DOWNLOAD_DIR", "/tmp/Content_download")
        self.ydl_opts = {**YDL_OPTS, "outtmpl": os.path.join(self.output_path, "%(title).180B-%(id)s.%(ext)s")}
        self.tiktok_opts = {
            **YDL_OPTS_TIKTOK,
            "outtmpl": os.path.join(self.output_path, "%(title).180B-%(id)s.%(ext)s"),
        }

        # imageio-ffmpeg bundles an ffmpeg executable in its wheel, avoiding
        # reliance on system packages that are not available in Vercel functions.
        try:
            import imageio_ffmpeg
            ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
            self.ydl_opts["ffmpeg_location"] = ffmpeg_path
            self.tiktok_opts["ffmpeg_location"] = ffmpeg_path
        except Exception:
            pass

    def download(self):
        os.makedirs(self.output_path, exist_ok=True)
        options = self.tiktok_opts if self.social == "tiktok" else self.ydl_opts
        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([self.url])
        files = [
            os.path.join(self.output_path, name)
            for name in os.listdir(self.output_path)
            if os.path.isfile(os.path.join(self.output_path, name))
            and not name.endswith((".part", ".ytdl"))
        ]
        if not files:
            raise RuntimeError("No se encontró el archivo descargado")
        return max(files, key=os.path.getmtime)
