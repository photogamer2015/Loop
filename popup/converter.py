from pathlib import Path
import subprocess


class ConversionError(Exception):
    pass


def convert_mp4_to_mp3(source_path, target_path):
    target = Path(target_path)
    target.parent.mkdir(parents=True, exist_ok=True)

    try:
        from imageio_ffmpeg import get_ffmpeg_exe
    except ImportError as exc:
        raise ConversionError(
            'Falta instalar imageio-ffmpeg. Ejecuta: pip install imageio-ffmpeg'
        ) from exc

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
        str(target),
    ]

    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        detail = result.stderr.strip() or 'No se pudo convertir el archivo.'
        raise ConversionError(detail[-500:])
