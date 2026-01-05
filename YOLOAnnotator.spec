# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['anotador_local.py'],
    pathex=[],
    binaries=[],
    datas=[('venv/lib/python3.13/site-packages/PIL', 'PIL')],
    hiddenimports=['PIL', 'PIL._tkinter_finder', 'PIL._imaging'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='YOLOAnnotator',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
