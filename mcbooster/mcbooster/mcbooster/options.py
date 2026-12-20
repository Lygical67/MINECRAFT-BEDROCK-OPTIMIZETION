"""Perfil de desempenho para o options.txt do Bedrock (com backup)."""
import shutil
from pathlib import Path

PROFILE = {
    "gfx_viewdistance": "8",
    "gfx_fancygraphics": "0",
    "gfx_transparentleaves": "0",
    "gfx_smoothlighting": "0",
    "gfx_fancyskies": "0",
    "gfx_particleviewdistance": "50",
    "gfx_bobbing": "0",
}


def optimize(path: Path, apply: bool = False) -> dict:
    """Altera so chaves que ja existem no arquivo. Retorna {chave: (antes, depois)}."""
    path = Path(path)
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    changes, out = {}, []
    for line in lines:
        key, sep, val = line.partition(":")
        if sep and key in PROFILE and val.strip() != PROFILE[key]:
            changes[key] = (val.strip(), PROFILE[key])
            line = f"{key}:{PROFILE[key]}"
        out.append(line)
    if apply and changes:
        shutil.copy2(path, path.with_suffix(".txt.bak"))
        path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return changes
