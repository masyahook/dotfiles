"""Shared Graphviz setup: locate neato and expose optional extra fonts to it.

The skill uses system fonts by default. Fonts dropped into assets/fonts are also
registered through a throwaway fontconfig file. Import `graphviz_session()`
instead of rebuilding that by hand.
"""
from __future__ import annotations

import contextlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from xml.sax.saxutils import escape

SKILL = Path(__file__).resolve().parent.parent
FONT_DIR = SKILL / "assets" / "fonts"


def find_neato(explicit: str | None = None) -> str:
    """Return a usable neato path, or explain how to install Graphviz."""
    if explicit:
        candidate = Path(explicit).expanduser().resolve()
        if not candidate.is_file():
            raise SystemExit(f"Graphviz executable not found: {candidate}")
        return str(candidate)
    found = shutil.which("neato")
    if found:
        return found
    if os.name == "nt":
        for program_files in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)")):
            if program_files:
                candidate = Path(program_files) / "Graphviz" / "bin" / "neato.exe"
                if candidate.is_file():
                    return str(candidate)
    raise SystemExit(
        "Graphviz was not found. Install it from https://graphviz.org/download/ "
        "and add its bin folder to PATH, or pass --neato path/to/neato"
    )


def _font_config(folder: Path) -> Path:
    chunks = [
        '<?xml version="1.0"?>',
        '<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">',
        "<fontconfig>",
    ]
    for standard in ("/etc/fonts/fonts.conf",
                     "/opt/homebrew/etc/fonts/fonts.conf",
                     "/usr/local/etc/fonts/fonts.conf"):
        if Path(standard).is_file():
            chunks.append(f'<include ignore_missing="yes">{escape(standard)}</include>')
            break
    chunks.append(f"<dir>{escape(FONT_DIR.as_posix())}</dir>")
    if os.name == "nt":
        win_fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        chunks.append(f"<dir>{escape(win_fonts.as_posix())}</dir>")
    chunks.append(f'<cachedir>{escape((folder / "cache").as_posix())}</cachedir>')
    chunks.append("</fontconfig>")
    config = folder / "fonts.conf"
    config.write_text("\n".join(chunks), encoding="utf-8")
    return config


@contextlib.contextmanager
def graphviz_session(neato: str | None = None):
    """Yield (neato_path, env) with assets/fonts registered."""
    resolved = find_neato(neato)
    with tempfile.TemporaryDirectory(prefix="graphviz_diagram_") as temp:
        env = os.environ.copy()
        env["FONTCONFIG_FILE"] = str(_font_config(Path(temp)))
        env["PANGOCAIRO_BACKEND"] = "fc"
        yield resolved, env


def run_neato(neato: str, env: dict, args: list[str], cwd: Path | None = None) -> str:
    """Run neato and surface its warnings, which usually mean a missing image."""
    result = subprocess.run([neato, *args], cwd=cwd, env=env,
                            capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit(f"neato failed:\n{result.stderr.strip()}")
    return result.stderr.strip()
