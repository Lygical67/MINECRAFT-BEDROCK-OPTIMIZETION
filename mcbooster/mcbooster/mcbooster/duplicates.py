"""Acha fotos repetidas (identicas, byte a byte) e move para quarentena."""
import hashlib
import os
import shutil
from collections import defaultdict
from pathlib import Path

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".heic", ".tiff"}
QUARANTINE = "_duplicadas_mcbooster"


def _hash(path: Path, first_only: bool = False) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        if first_only:
            h.update(fh.read(65536))
        else:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
    return h.hexdigest()


def find_duplicates(folder: Path) -> list[list[Path]]:
    folder = Path(folder)
    by_size = defaultdict(list)
    for dirpath, dirnames, filenames in os.walk(folder):
        dirnames[:] = [d for d in dirnames if d != QUARANTINE]
        for n in filenames:
            p = Path(dirpath) / n
            if p.suffix.lower() in IMAGE_EXT and not p.is_symlink():
                try:
                    by_size[p.stat().st_size].append(p)
                except OSError:
                    pass
    groups = []
    for same_size in by_size.values():
        if len(same_size) < 2:
            continue
        by_head = defaultdict(list)
        for p in same_size:
            try:
                by_head[_hash(p, True)].append(p)
            except OSError:
                pass
        for cand in by_head.values():
            if len(cand) < 2:
                continue
            by_full = defaultdict(list)
            for p in cand:
                try:
                    by_full[_hash(p)].append(p)
                except OSError:
                    pass
            for g in by_full.values():
                if len(g) > 1:
                    # mantem o mais antigo (e de caminho mais curto)
                    g.sort(key=lambda x: (x.stat().st_mtime, len(str(x))))
                    groups.append(g)
    return groups


def quarantine(groups, folder: Path, apply: bool = False):
    """Move as copias (nunca a original) para a pasta de quarentena."""
    qdir = Path(folder) / QUARANTINE
    count = size = 0
    for g in groups:
        for dup in g[1:]:
            size += dup.stat().st_size
            count += 1
            if apply:
                qdir.mkdir(exist_ok=True)
                dest = qdir / dup.name
                i = 1
                while dest.exists():
                    dest = qdir / f"{dup.stem}_{i}{dup.suffix}"
                    i += 1
                shutil.move(str(dup), str(dest))
    return count, size
