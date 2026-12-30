#!/usr/bin/env python3
"""Testes da geração e importação de configurações (não abre janelas nem altera o seu sistema)."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

os.environ["HOME"] = tempfile.mkdtemp()
os.environ.pop("XDG_CONFIG_HOME", None)
SRC = Path(__file__).resolve().parent.parent / "src" / "i3-manager"
app = {"__name__": "i3manager"}
exec(compile(SRC.read_text(encoding="utf-8"), str(SRC), "exec"), app)
generate, parse, DEFAULT = app["generate"], app["parse_i3"], app["DEFAULT"]

MANUAL = r'''# meu comentario
set $mod Mod4
set $f Noto Sans 11
set $g 12
font pango:$f
gaps inner $g
for_window [title="\[x\]"] floating enable
'''


class Testes(unittest.TestCase):
    def test_ida_e_volta_do_padrao(self):
        text = generate(DEFAULT)
        self.assertEqual(text, generate(parse(text)))

    def test_importacao_manual(self):
        out = generate(parse(MANUAL))
        for trecho in ("set $f Noto Sans 11", "gaps inner 12", r'[title="\[x\]"] floating', "meu comentario"):
            self.assertIn(trecho, out)
        self.assertEqual(out, generate(parse(out)))

    def test_link_simbolico_continua_link(self):
        d = Path(tempfile.mkdtemp())
        (d / "real").write_text("a")
        (d / "link").symlink_to(d / "real")
        app["write_atomic"](d / "link", "b")
        self.assertTrue((d / "link").is_symlink())
        self.assertEqual((d / "real").read_text(), "b")

    def test_scripts_gerados(self):
        menu = app["render_powermenu"](DEFAULT["rofi"])
        self.assertNotIn("systemctl -i", menu)
        for script in (menu, app["render_calendar"](DEFAULT["polybar"]), app["generate_launch"](DEFAULT["polybar"])):
            subprocess.run(["bash", "-n"], input=script, text=True, check=True)


if __name__ == "__main__":
    unittest.main()
