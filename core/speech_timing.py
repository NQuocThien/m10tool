"""Caption boundaries from Edge word events or local pauses in decoded speech."""
import json
import re
import subprocess
from pathlib import Path

import numpy as np

from .config import FFMPEG_PATH
from .editorial import fingerprint
from .vi_text import normalize_for_tts


def save_words(audio, words):
    path = Path(audio).with_suffix(".words.json")
    path.write_text(json.dumps({"audio": fingerprint(audio), "words": words},
                               ensure_ascii=False), encoding="utf-8")


def _tokens(text):
    return re.findall(r"\w+", text.casefold())


def word_splits(audio, chunks, speed=1):
    path = Path(audio).with_suffix(".words.json")
    if not path.is_file():
        return []
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload["audio"] != fingerprint(audio):
            return []
        tokens, offsets = [], []
        for w in payload["words"]:
            parts = _tokens(w["text"])
            tokens.extend(parts)
            offsets.extend([float(w["start"])] * len(parts))
        groups = [_tokens(normalize_for_tts(chunk)) for chunk in chunks]
        if not tokens or sum(groups, []) != tokens or not all(groups):
            return []
        # Short audio has its leading silence trimmed before atempo.
        lead = offsets[0] if speed != 1 else 0
        return [(offsets[k] - lead) / speed for k in np.cumsum(list(map(len, groups)))[:-1]]
    except (ValueError, KeyError, IndexError, TypeError, OSError):
        return []


def speech_splits(audio, chunks, duration):
    """Estimate boundaries from cumulative voiced frames and nearby energy minima."""
    cmd = [FFMPEG_PATH, "-v", "error", "-i", str(audio), "-ac", "1",
           "-ar", "16000", "-f", "s16le", "-"]
    pcm = subprocess.run(cmd, capture_output=True, timeout=30, check=True).stdout
    data = np.frombuffer(pcm, dtype="<i2").astype(np.float32)
    frames = len(data) // 160
    if frames < 10:
        return []
    rms = np.sqrt((data[:frames * 160].reshape(-1, 160) ** 2).mean(axis=1))
    level = np.percentile(rms, 90)
    if level < 1:
        return []
    energy = np.convolve(np.clip(rms / level, 0, 1), np.ones(5)/5, mode="same")
    weight = np.cumsum(np.clip(energy * 7, 0, 1))
    syllables = [sum(max(1, len(t) * .68) if t.isdigit() else 1
                     for t in _tokens(normalize_for_tts(c))) or 1 for c in chunks]
    times = []
    for share in np.cumsum(syllables)[:-1] / sum(syllables):
        mid = int(np.searchsorted(weight, weight[-1] * share))
        span = min(32, max(4, int(duration * 24 / len(chunks))))
        idx = np.arange(max(1, mid-span), min(frames, mid+span+1))
        best = idx[np.argmin(energy[idx] + .23 * ((idx-mid)/span)**2)]
        times.append(float(best) / 100)
    return times


def align(cues, audio, duration, original=None, speed=1):
    if len(cues) < 2:
        return cues
    chunks = [c["text"] for c in cues]
    points = word_splits(original or audio, chunks, speed)
    if not points:
        points = speech_splits(audio, chunks, duration)
    if not points:
        return cues
    floor = min(.32, duration / len(chunks) / 2)
    prev = 0
    for i, point in enumerate(points):
        end = round(max(prev + floor, min(point, duration - floor * (len(chunks)-1-i))), 3)
        cues[i]["end"] = cues[i+1]["start"] = end
        prev = end
    return cues
