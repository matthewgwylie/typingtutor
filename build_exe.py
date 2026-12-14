#!/usr/bin/env python3
"""Build a stand-alone SparkleKeys executable with PyInstaller.

    python build_exe.py

On Windows this produces dist\\SparkleKeys.exe, which runs on PCs without Python.
PyInstaller is installed automatically if it is missing.
"""
import importlib.util
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def ensure_pyinstaller():
    if importlib.util.find_spec("PyInstaller") is not None:
        return
    print("PyInstaller not found - installing it (one time only)...", flush=True)
    cmd = [sys.executable, "-m", "pip", "install", "-r",
           os.path.join(HERE, "requirements-build.txt")]
    if subprocess.call(cmd) != 0:
        # e.g. a system-wide Python without write access
        if subprocess.call(cmd[:4] + ["--user"] + cmd[4:]) != 0:
            sys.exit("Could not install PyInstaller. Run:  pip install pyinstaller")


def main():
    try:
        import tkinter  # noqa: F401
    except ImportError:
        sys.exit("This Python has no Tkinter. Install Python from python.org "
                 "(tick 'tcl/tk and IDLE') and try again.")
    ensure_pyinstaller()
    os.chdir(HERE)
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
           "--distpath", os.path.join(HERE, "dist"), "--workpath", os.path.join(HERE, "build"),
           os.path.join(HERE, "SparkleKeys.spec")]
    print(" ".join(cmd), flush=True)
    rc = subprocess.call(cmd)
    if rc != 0:
        sys.exit(rc)
    name = "SparkleKeys.exe" if sys.platform.startswith("win") else "SparkleKeys"
    print("\nDone!  Your program is at:  " + os.path.join(HERE, "dist", name))


if __name__ == "__main__":
    main()
