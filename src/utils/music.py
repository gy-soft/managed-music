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