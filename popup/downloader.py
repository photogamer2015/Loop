from pathlib import Path
import re
import subprocess
from uuid import uuid4

from django.conf import settings

from .converter import ConversionError


def download_url_as_mp3(url):
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        from yt_dlp import YoutubeDL
    except ImportError as exc:
        raise ConversionError(
            'Falta instalar yt-dlp o imageio-ffmpeg. Ejecuta: pip install -r requirements.txt'
        ) from exc

    output_id = uuid4().hex
    download_dir = settings.MEDIA_ROOT / 'url_downloads'
    output_template = str(download_dir / f'{output_id}.%(ext)s')
    final_audio = download_dir / f'{output_id}.mp3'
    download_dir.mkdir(parents=True, exist_ok=True)

    options = {
        'format': 'bestaudio/best',
        'outtmpl': output_template,
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        'noprogress': True,
        'socket_timeout': 25,
        'retries': 3,
        'fragment_retries': 3,
        'source_address': '0.0.0.0',
        'extractor_args': {
            'youtube': ['player_client=tv']
        },
    }

    cookies_path = settings.BASE_DIR / 'cookies.txt'
    if cookies_path.exists():
        options['cookiefile'] = str(cookies_path)

    try:
        with YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=True)
    except Exception as exc:
        clean_error = re.sub(r'\x1b\[[0-9;]*m', '', str(exc))
        if 'Sign in to confirm' in clean_error or 'bot' in clean_error.lower():
            clean_error = 'YouTube bloqueo esa descarga. Prueba con otro enlace publico o sube el MP4.'
        raise ConversionError(clean_error) from exc

    source_files = [
        path for path in download_dir.glob(f'{output_id}.*')
        if path.name != final_audio.name
    ]

    if final_audio.exists():
        source_path = final_audio
    elif source_files:
        source_path = source_files[0]
        command = [
            get_ffmpeg_exe(),
            '-y',
            '-i',
            str(source_path),
            '-vn',
            '-codec:a',
            'libmp3lame',
            '-q:a',
            '2',
            str(final_audio),
        ]
        result = subprocess.run(command, capture_output=True, text=True, timeout=120)
        if result.returncode != 0:
            detail = result.stderr.strip() or 'No se pudo convertir la URL a MP3.'
            raise ConversionError(detail[-500:])
        source_path.unlink(missing_ok=True)
    else:
        raise ConversionError('No se encontro el archivo descargado desde la URL.')

    title = info.get('title') or 'Cancion desde URL'
    relative_audio = f'url_downloads/{final_audio.name}'
    return title, relative_audio
