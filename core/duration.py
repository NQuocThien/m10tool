"""Read the final container before considering FFmpeg. Never guess from file size."""
import math
import re
import struct
import subprocess
from pathlib import Path


def _boxes(f, start, end):
    while start + 8 <= end:
        f.seek(start)
        size, kind = struct.unpack(">I4s", f.read(8))
        header = 8
        if size == 1:
            size, = struct.unpack(">Q", f.read(8))
            header = 16
        elif size == 0:
            size = end - start
        if size < header or start + size > end:
            return
        yield kind, start + header, start + size
        start += size


def movie_seconds(path):
    """ISO BMFF movie header. Supports extended boxes and version 1 mvhd."""
    path = Path(path)
    try:
        with path.open("rb") as f:
            for kind, start, end in _boxes(f, 0, path.stat().st_size):
                if kind != b"moov":
                    continue
                for tag, p, q in _boxes(f, start, end):
                    if tag != b"mvhd":
                        continue
                    f.seek(p)
                    version = f.read(1)
                    if version not in (b"\0", b"\1"):
                        return None
                    big = version == b"\1"
                    if q - p < (32 if big else 20):
                        return None
                    f.seek(p + (20 if big else 12))
                    scale, length = struct.unpack(">IQ" if big else ">II", f.read(12 if big else 8))
                    if scale and 0 < length < 2 ** (64 if big else 32) - 1:
                        return length / scale
    except (OSError, struct.error):
        pass
    return None


def media_seconds(path):
    path = Path(path)
    if path.suffix.lower() in (".mp4", ".mov", ".m4v"):
        duration = movie_seconds(path)
        if duration:
            return duration
    try:
        import imageio_ffmpeg
        result = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-i", str(path)],
                                capture_output=True, timeout=15)
        hit = re.search(rb"Duration:\s*(\d+):(\d+):([\d.]+)", result.stderr)
        if hit:
            hours, minutes, seconds = map(float, hit.groups())
            total = hours * 3600 + minutes * 60 + seconds
            if total > 0 and math.isfinite(total):
                return total
    except (ImportError, OSError, RuntimeError, subprocess.TimeoutExpired, ValueError):
        pass
    return None
