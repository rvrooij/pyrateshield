# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

#Data files that need to be copied over are: constants.yml, defaults.yml, and quickmap/archer.yml and quickmap/MCNP.pickle
a = Analysis(['app.py'],
             pathex=['C:\\Users\\Jochen van Osch\\isala\\pyrateshield\\pyrateshield'],
             binaries=[],
             datas=[],
             hiddenimports=[],
             hookspath=[],
             runtime_hooks=[],
             excludes=[],
             win_no_prefer_redirects=False,
             win_private_assemblies=False,
             cipher=block_cipher,
             noarchive=False)
pyz = PYZ(a.pure, a.zipped_data,
             cipher=block_cipher)
exe = EXE(pyz,
          a.scripts,
          [],
          exclude_binaries=True,
          debug=True,
          bootloader_ignore_signals=False,
          strip=False,
          upx=True,
          console=True,
          name='pyrateshield',
          icon='pyrateshield.ico')
coll = COLLECT(exe,
               a.binaries,
               a.zipfiles,
               a.datas,
               strip=False,
               upx=True,
               upx_exclude=[],
               name='pyrateshield',
               icon='pyrateshield.ico')

