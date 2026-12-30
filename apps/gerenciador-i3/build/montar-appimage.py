#!/usr/bin/env python3
"""Monta o AppImage a partir dos pacotes oficiais do Ubuntu 22.04.

Precisa de: apt-get, dpkg-deb, mksquashfs, glib-compile-schemas e o chaveiro do Ubuntu.
Uso: python3 -I build/montar-appimage.py [pasta-de-saída]
"""
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
RUNTIME = "https://github.com/AppImage/type2-runtime/releases/download/continuous/runtime-x86_64"
NOME = "Gerenciador-do-i3-x86_64.AppImage"
CHAVE = "/usr/share/keyrings/ubuntu-archive-keyring.gpg"


def run(*cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def main():
    saida = Path(sys.argv[1] if len(sys.argv) > 1 else "dist").resolve()
    saida.mkdir(parents=True, exist_ok=True)
    manifesto = {}
    for linha in (AQUI / "arquivos.tsv").read_text().splitlines():
        pacote, arquivo = linha.split("\t")
        manifesto.setdefault(pacote, []).append(arquivo)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for d in ("state/lists/partial", "cache/archives/partial", "debs", "pkg", "app"):
            (tmp / d).mkdir(parents=True)
        (tmp / "state/status").touch()
        (tmp / "sources.list").write_text("".join(
            f"deb [signed-by={CHAVE}] http://archive.ubuntu.com/ubuntu {s} main universe\n"
            for s in ("jammy", "jammy-updates", "jammy-security")))
        (tmp / "apt.conf").write_text(
            f'Dir::Etc::sourcelist "{tmp}/sources.list";\nDir::Etc::sourceparts "-";\n'
            f'Dir::State "{tmp}/state";\nDir::State::status "{tmp}/state/status";\n'
            f'Dir::Cache "{tmp}/cache";\nAPT::Architecture "amd64";\nAPT::Sandbox::User "root";\n')
        env = dict(os.environ, APT_CONFIG=str(tmp / "apt.conf"))
        run("apt-get", "update", "-qq", env=env)
        run("apt-get", "download", "-qq", *sorted(manifesto), env=env, cwd=tmp / "debs")

        app = tmp / "app"
        fontes = []
        for deb in sorted((tmp / "debs").glob("*.deb")):
            campo = lambda f: run("dpkg-deb", f"--showformat=${{{f}}}", "-W", str(deb),  # noqa: E731
                                  capture_output=True, text=True).stdout
            pacote = campo("Package")
            fontes.append((pacote, campo("Version"), campo("source:Package"), campo("source:Version")))
            raiz = tmp / "pkg" / pacote
            run("dpkg-deb", "-x", str(deb), str(raiz))

        for pacote, arquivos in manifesto.items():
            for arq in arquivos:
                candidatos = [arq, arq[4:] if arq.startswith("usr/") else "usr/" + arq]
                for c in candidatos:
                    origem = tmp / "pkg" / pacote / c
                    if origem.exists() or origem.is_symlink():
                        break
                else:
                    sys.exit(f"Não encontrado em {pacote}: {arq}")
                destino = app / arq
                destino.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(origem, destino, follow_symlinks=False)

        # licença de cada pacote (algumas são links para a de outro pacote do mesmo código-fonte)
        for pacote, *_ in fontes:
            doc = tmp / "pkg" / pacote / "usr/share/doc" / pacote
            nome_doc = os.path.basename(os.readlink(doc)) if doc.is_symlink() else pacote
            for base in [pacote] + sorted(p.name for p in (tmp / "pkg").iterdir()):
                lic = tmp / "pkg" / base / "usr/share/doc" / nome_doc / "copyright"
                if lic.is_file():
                    destino = app / "usr/share/doc" / pacote / "copyright"
                    destino.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(lic, destino)
                    break
            else:
                print("aviso: sem arquivo de licença para", pacote)

        shutil.copytree(AQUI / "appdir", app, dirs_exist_ok=True)
        (app / ".DirIcon").symlink_to("i3-manager.png")
        (app / "usr/bin").mkdir(parents=True, exist_ok=True)
        shutil.copy(RAIZ / "src/i3-manager", app / "usr/bin/i3-manager")
        shutil.copy(RAIZ.parent.parent / "LICENSE", app / "LICENSE")
        for exe in (app / "AppRun", app / "usr/bin/i3-manager"):
            exe.chmod(0o755)
        run("glib-compile-schemas", str(app / "usr/share/glib-2.0/schemas"))

        lista = ["Pacotes do Ubuntu 22.04 incluídos neste AppImage, com o código-fonte de cada um.",
                 "As licenças estão em usr/share/doc/<pacote>/copyright.", ""]
        lista += [f"{p} {v} — https://launchpad.net/ubuntu/+source/{s}/{sv}" for p, v, s, sv in sorted(fontes)]
        texto = "\n".join(lista) + "\n"
        (app / "TERCEIROS.txt").write_text(texto, encoding="utf-8")
        (saida / "TERCEIROS.txt").write_text(texto, encoding="utf-8")

        if os.environ.get("RUNTIME"):
            runtime = Path(os.environ["RUNTIME"]).read_bytes()
        else:
            runtime = urllib.request.urlopen(RUNTIME, timeout=120).read()
        fs = tmp / "app.squashfs"
        run("mksquashfs", str(app), str(fs), "-root-owned", "-noappend", "-comp", "zstd", "-quiet", "-no-progress")
        final = saida / NOME
        final.write_bytes(runtime + fs.read_bytes())
        final.chmod(0o755)
        print("Pronto:", final)


if __name__ == "__main__":
    main()
