"""Descobre onde ficam os caches do Minecraft Bedrock e do sistema."""
import os
import tempfile
from pathlib import Path

from .cleaner import Target

WIN_PACKAGES = (
    "Microsoft.MinecraftUWP_8wekyb3d8bbwe",       # Bedrock (loja)
    "Microsoft.MinecraftWindowsBeta_8wekyb3d8bbwe",  # Preview
)
ANDROID_ROOTS = (
    Path("/storage/emulated/0/Android/data/com.mojang.minecraftpe"),
    Path.home() / "storage/shared/Android/data/com.mojang.minecraftpe",  # Termux
)


def bedrock_roots():
    roots = []
    if os.name == "nt":
        local = os.environ.get("LOCALAPPDATA")
        if local:
            roots += [Path(local) / "Packages" / p for p in WIN_PACKAGES]
    roots += list(ANDROID_ROOTS)
    return [r for r in roots if r.exists()]


def minecraft_targets():
    targets = []
    for root in bedrock_roots():
        tag = root.name.split("_")[0].split(".")[-1]
        for rel in ("TempState", "LocalCache", "AC/INetCache", "AC/Temp",
                    "cache", "files/games/com.mojang/logs",
                    "LocalState/games/com.mojang/logs"):
            p = root / rel
            if p.exists():
                targets.append(Target(f"Minecraft ({tag}) {rel}", p))
    return targets


def system_targets():
    targets = [Target("Temp do sistema (arquivos > 2 dias)",
                      Path(tempfile.gettempdir()), min_age_days=2)]
    home = Path.home()
    if os.name != "nt":
        targets.append(Target("Miniaturas (~/.cache/thumbnails)",
                              home / ".cache" / "thumbnails", min_age_days=1))
    else:
        local = os.environ.get("LOCALAPPDATA")
        if local:
            targets.append(Target("INetCache do Windows",
                                  Path(local) / "Microsoft/Windows/INetCache",
                                  min_age_days=2))
    return [t for t in targets if t.path.exists()]


def minecraft_options_files():
    files = []
    for root in bedrock_roots():
        for rel in ("LocalState/games/com.mojang/minecraftpe/options.txt",
                    "files/games/com.mojang/minecraftpe/options.txt"):
            f = root / rel
            if f.exists():
                files.append(f)
    return files
