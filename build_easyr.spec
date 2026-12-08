# -*- mode: python ; coding: utf-8 -*-
# Build recomendado (--onedir + metadados de versão) para reduzir falsos positivos no Windows Defender.
# Para gerar: pyinstaller build_easyr.spec

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('GUI/interface.html', 'GUI'),
        ('GUI/estilo.css', 'GUI'),
        ('GUI/app.js', 'GUI'),
        ('GUI/qrcode_lattes.png', 'GUI'),
        ('GUI/js/*.js', 'GUI/js'),
        ('icone_easyr.ico', '.'),
        ('LICENSE', '.'),
        ('CITATION.cff', '.'),
    ],
    hiddenimports=[
        'openpyxl',
        'xlrd',
        'odf',
        'PIL.Image',
        'PIL.ImageTk',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'scipy',
        'IPython',
        'notebook',
        'jupyter',
        'pytest',
        'PyQt5',
        'PyQt6',
        'PySide2',
        'PySide6',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='EasyR',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # UPX aumenta muito falsos positivos de antivirus — manter desativado
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    uac_admin=False,
    uac_uiaccess=False,
    icon='icone_easyr.ico',
    version='version_info.txt',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='EasyR',
)
