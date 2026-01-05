# -*- mode: python ; coding: utf-8 -*-

import os
from PyInstaller.utils.hooks import collect_all

# Obtener la ruta del entorno virtual
venv_path = os.path.join(os.path.dirname(__file__), 'venv')

# Configurar rutas para PIL/Pillow
pil_datas = []
pil_hiddenimports = []

# Intentar encontrar PIL en diferentes ubicaciones posibles
pil_paths_to_check = [
    os.path.join(venv_path, 'Lib', 'site-packages', 'PIL'),
    os.path.join(venv_path, 'lib', 'site-packages', 'PIL'),
    os.path.join(os.path.dirname(__file__), 'PIL'),
]

for pil_path in pil_paths_to_check:
    if os.path.exists(pil_path):
        print(f"Encontrado PIL en: {pil_path}")
        pil_datas = [(pil_path, 'PIL')]
        break

# Si no se encuentra PIL en rutas específicas, usar collect_all
if not pil_datas:
    try:
        # Usar hook de PyInstaller para Pillow
        datas, binaries, hiddenimports = collect_all('PIL')
        pil_datas = datas
        pil_hiddenimports = hiddenimports
        print("Usando collect_all para PIL")
    except:
        print("Advertencia: No se pudo encontrar PIL automáticamente")

a = Analysis(
    ['anotador_local.py'],
    pathex=[],
    binaries=[],
    datas=pil_datas,
    hiddenimports=[
        'PIL',
        'PIL._tkinter_finder',
        'PIL._imaging',
        'PIL._imagingtk',
        'PIL.Image',
        'PIL.ImageTk',
        'tkinter',
        'PIL.features',
        'PIL.ImageFile',
        'PIL.ImageOps',
        'PIL.ImageDraw',
        'PIL.ImageColor',
        'PIL.ImageFilter',
    ] + pil_hiddenimports,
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
    name='anotador_local',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Cambia a False para aplicación de ventana
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Puedes añadir un icono aquí
)