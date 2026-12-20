import os
import time
from pathlib import Path

from mcbooster.cleaner import Target, clean, is_safe
from mcbooster.duplicates import QUARANTINE, find_duplicates, quarantine
from mcbooster.options import optimize
from mcbooster.cli import main


def mk(p: Path, data=b"x", age_days=0):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    t = time.time() - age_days * 86400
    os.utime(p, (t, t))
    return p


def test_dry_run_nao_apaga(tmp_path):
    f = mk(tmp_path / "c" / "a.bin", b"1234")
    r = clean(Target("t", tmp_path / "c"), apply=False)
    assert (r.files, r.bytes) == (1, 4) and f.exists()


def test_apaga_e_remove_pastas_vazias(tmp_path):
    f = mk(tmp_path / "c" / "sub" / "a.bin")
    clean(Target("t", tmp_path / "c"), apply=True)
    assert not f.exists() and not (tmp_path / "c" / "sub").exists()


def test_respeita_idade(tmp_path):
    novo = mk(tmp_path / "c" / "novo")
    velho = mk(tmp_path / "c" / "velho", age_days=5)
    clean(Target("t", tmp_path / "c", min_age_days=2), apply=True)
    assert novo.exists() and not velho.exists()


def test_nunca_toca_mundos(tmp_path):
    w = mk(tmp_path / "c" / "minecraftWorlds" / "level.dat")
    assert not is_safe(tmp_path / "minecraftWorlds")
    clean(Target("t", tmp_path / "c"), apply=True)
    assert w.exists()
    assert clean(Target("t", tmp_path / "minecraftWorlds"), True).files == 0


def test_duplicadas(tmp_path):
    a = mk(tmp_path / "a.jpg", b"foto" * 100, age_days=3)
    b = mk(tmp_path / "x" / "b.jpg", b"foto" * 100)
    c = mk(tmp_path / "c.jpg", b"outra" * 100)
    g = find_duplicates(tmp_path)
    assert len(g) == 1 and g[0][0] == a
    assert quarantine(g, tmp_path, apply=False)[0] == 1 and b.exists()
    quarantine(g, tmp_path, apply=True)
    assert a.exists() and c.exists() and not b.exists()
    assert (tmp_path / QUARANTINE / "b.jpg").exists()
    assert find_duplicates(tmp_path) == []  # ignora a quarentena


def test_options_backup(tmp_path):
    f = tmp_path / "options.txt"
    f.write_text("gfx_viewdistance:32\ngfx_fancygraphics:1\nmp_username:Steve\n")
    ch = optimize(f, apply=False)
    assert ch["gfx_viewdistance"] == ("32", "8") and "32" in f.read_text()
    optimize(f, apply=True)
    txt = f.read_text()
    assert "gfx_viewdistance:8" in txt and "mp_username:Steve" in txt
    assert f.with_suffix(".txt.bak").exists()


def test_cli_roda(tmp_path, capsys):
    mk(tmp_path / "a.png", b"z"); mk(tmp_path / "b.png", b"z")
    assert main(["fotos", "--fotos", str(tmp_path)]) == 0
    assert "1 copias" in capsys.readouterr().out
