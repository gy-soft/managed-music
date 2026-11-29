import os

import ffmpeg

DEFAULT_SAMPLE_RATE = 44100

def get_sample_rate(path: str):
    try:
        probe = ffmpeg.probe(path)
        audio_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'audio'), None)
        if audio_stream and 'sample_rate' in audio_stream:
            return int(audio_stream['sample_rate'])
    except Exception as e:
        print(f"⚠️  No se pudo analizar el sample rate de {os.path.basename(path)}: {e}")
    
    return DEFAULT_SAMPLE_RATE

def get_cue_flac(path: str):
    try:
        try:
            with open(path, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except UnicodeDecodeError:
            with open(path, "r", encoding="iso-8859-1") as f:
                lines = f.readlines()

        for line in lines:
            stripped = line.strip()
            if stripped.startswith("FILE "):
                # El formato estándar es: FILE "nombre del archivo" TYPE
                # Buscamos el contenido entre comillas
                if '"' in stripped:
                    return stripped.split('"')[1]
                else:
                    # Si no hay comillas, tomamos la segunda palabra
                    parts = stripped.split()
                    return parts[1] if len(parts) > 1 else ""
    except Exception as e:
        print(f"⚠️ Error al procesar el archivo CUE {path}: {e}")
    return ""