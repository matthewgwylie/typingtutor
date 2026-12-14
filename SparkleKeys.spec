# -*- mode: python ; coding: utf-8 -*-
# PyInstaller recipe for a single-file, no-console SparkleKeys.exe.
# Build it with build_exe.py (or from Visual Studio, see README).
import os
import sys

here = os.path.abspath(SPECPATH)
is_windows = sys.platform.startswith("win")

a = Analysis(
    [os.path.join(here, "run_sparklekeys.py")],
    pathex=[here],
    datas=[(os.path.join(here, "sparklekeys", "assets"), os.path.join("sparklekeys", "assets"))],
    hiddenimports=["sparklekeys.scenes"],
    excludes=["numpy", "PIL", "matplotlib", "pytest", "unittest", "pydoc_data"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="SparkleKeys",
    console=False,
    upx=False,
    icon=os.path.join(here, "sparklekeys", "assets", "sparklekeys.ico"),
    version=os.path.join(here, "tools", "version_info.txt") if is_windows else None,
)
