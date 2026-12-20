"""Limpeza segura de cache. Por padrao NAO apaga nada (simulacao)."""
import os
import time
from dataclasses import dataclass
from pathlib import Path

# Nunca entra nessas pastas: mundos e conteudo do jogador.
PROTECTED = {"minecraftworlds", "behavior_packs", "resource_packs",
             "skin_packs", "world_templates", "development_resource_packs",
             "development_behavior_packs"}


@dataclass
class Target:
    label: str
    path: Path
    min_age_days: float = 0


@dataclass
class Result:
    label: str
    files: int = 0
    bytes: int = 0
    errors: int = 0


def is_safe(path: Path) -> bool:
    path = Path(path)
    if {p.lower() for p in path.parts} & PROTECTED:
        return False
    if path == Path(path.anchor) or path == Path.home():
        return False
    return True


def clean(target: Target, apply: bool = False, now: float | None = None) -> Result:
    res = Result(target.label)
    root = Path(target.path)
    if not root.is_dir() or not is_safe(root):
        return res
    cutoff = (now or time.time()) - target.min_age_days * 86400
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d.lower() not in PROTECTED]
        for name in filenames:
            f = Path(dirpath) / name
            try:
                if f.is_symlink():
                    continue
                st = f.stat()
                if target.min_age_days and st.st_mtime > cutoff:
                    continue
                if apply:
                    f.unlink()
                res.files += 1
                res.bytes += st.st_size
            except OSError:  # arquivo em uso / sem permissao
                res.errors += 1
    if apply:  # remove pastas vazias (sem apagar a raiz)
        for dirpath, _, _ in os.walk(root, topdown=False):
            if Path(dirpath) != root:
                try:
                    os.rmdir(dirpath)
                except OSError:
                    pass
    return res
