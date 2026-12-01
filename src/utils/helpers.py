from datetime import datetime

def format_file_size(size_bytes):
    units = ['B', 'KB', 'MB', 'GB', 'TB', 'PB']
    size = float(size_bytes)
    for unit in units:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} EB"

def format_timestamp(timestamp_ms):
    dt = datetime.fromtimestamp(timestamp_ms / 1000)
    return dt.strftime('%Y-%m-%d %H:%M:%S')

def normalize_path(path):
    path = path.replace('//', '/')
    if not path.startswith('/'):
        path = '/' + path
    return path

def build_full_path(base_path, name):
    base = base_path.rstrip('/')
    return normalize_path(f"{base}/{name}")
