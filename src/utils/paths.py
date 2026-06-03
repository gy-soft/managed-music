from pathlib import Path


def cleanup_path(path: str):
    new_path = path.strip()

    return new_path

def full_path(m3u: str, flac: str):
    base_path = Path(m3u).parent
    full = base_path.joinpath(cleanup_path(flac))
    return str(full)