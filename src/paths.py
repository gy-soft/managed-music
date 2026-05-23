import os


def cleanup_path(path: str):
    new_path = path.strip()

    return new_path

def full_path(base_path: str, filename: str):
    return os.path.join(base_path, cleanup_path(filename))