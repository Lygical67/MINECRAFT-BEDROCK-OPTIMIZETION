import argparse
from pathlib import Path

from . import __version__, paths
from .cleaner import clean
from .duplicates import find_duplicates, quarantine
from .options import optimize


def fmt(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def do_clean(targets, apply):
    total = 0
    for t in targets:
        r = clean(t, apply)
        total += r.bytes
        print(f"  {r.label}: {r.files} arquivos, {fmt(r.bytes)}"
              + (f" ({r.errors} em uso/ignorados)" if r.errors else ""))
    return total


def main(argv=None):
    ap = argparse.ArgumentParser(prog="mcbooster",
        description="Otimiza Minecraft Bedrock: limpa cache, fotos repetidas e opcoes.")
    ap.add_argument("comando", choices=["tudo", "cache", "fotos", "opcoes"])
    ap.add_argument("--aplicar", action="store_true",
                    help="executa de verdade (sem isso e so simulacao)")
    ap.add_argument("--fotos", type=Path, default=Path.home() / "Pictures",
                    help="pasta de fotos para procurar repetidas")
    ap.add_argument("--versao", action="version", version=__version__)
    a = ap.parse_args(argv)
    apply = a.aplicar
    print(("== MODO REAL ==" if apply else "== SIMULACAO (use --aplicar) =="))

    if a.comando in ("tudo", "cache"):
        print("\n[Cache do Minecraft]")
        t = do_clean(paths.minecraft_targets(), apply)
        print("\n[Cache do sistema]")
        t += do_clean(paths.system_targets(), apply)
        print(f"\nTotal {'liberado' if apply else 'liberavel'}: {fmt(t)}")

    if a.comando in ("tudo", "fotos"):
        print(f"\n[Fotos repetidas em {a.fotos}]")
        if a.fotos.is_dir():
            groups = find_duplicates(a.fotos)
            n, s = quarantine(groups, a.fotos, apply)
            print(f"  {len(groups)} grupos, {n} copias, {fmt(s)} "
                  + ("movidas para a pasta _duplicadas_mcbooster" if apply
                     else "seriam movidas (nada e apagado, vai para quarentena)"))
        else:
            print("  pasta nao encontrada")

    if a.comando in ("tudo", "opcoes"):
        print("\n[Opcoes graficas do Minecraft]")
        files = paths.minecraft_options_files()
        if not files:
            print("  options.txt nao encontrado")
        for f in files:
            ch = optimize(f, apply)
            for k, (b, d) in ch.items():
                print(f"  {k}: {b} -> {d}")
            if not ch:
                print("  ja esta otimizado")
            elif apply:
                print("  backup salvo em options.txt.bak")
    return 0
