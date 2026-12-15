"""Separate audio utility for media you are authorized to download and convert."""
import shutil
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp

ROOT = Path(__file__).resolve().parent
DOWNLOADS = ROOT / 'downloads'


def download_audio(url):
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        raise RuntimeError('Install FFmpeg and FFprobe and add them to PATH.')
    if urlparse(url).scheme not in ('http', 'https'):
        raise ValueError('Enter an HTTP or HTTPS media URL.')
    DOWNLOADS.mkdir(exist_ok=True)
    options = {
        'format': 'bestaudio/best',
        'outtmpl': str(DOWNLOADS / '%(title).150s [%(id)s].%(ext)s'),
        'postprocessors': [
            {'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'},
            {'key': 'FFmpegMetadata'},
        ],
        'windowsfilenames': True, 'noplaylist': True,
        'retries': 3, 'fragment_retries': 3, 'continuedl': True,
        'overwrites': False,
        'download_archive': str(DOWNLOADS / 'downloaded.txt'),
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        return ydl.download([url])


if __name__ == '__main__':
    try:
        url = input('Authorized media URL: ').strip()
        permission = input('Do you have permission to download and convert this media, and does the service allow it? (y/n): ').strip().lower()
        if not url or permission != 'y':
            print('Cancelled.')
        else:
            raise SystemExit(download_audio(url))
    except (RuntimeError, ValueError, yt_dlp.utils.DownloadError) as exc:
        print(f'Error: {exc}')
        raise SystemExit(1)
