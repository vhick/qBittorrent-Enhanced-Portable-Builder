"""Build one ZIP with a single PortableApps-compliant parent folder."""
import configparser
from build import APP_ID
from pathlib import Path
import zipfile


def verify(root):
    expected = ['qBittorrentEnhancedPortable.exe','App/qBittorrent/qbittorrent.exe',
                'App/Python/python.exe','App/Python/python314.zip','App/Python/python314._pth',
                'App/AppInfo/appinfo.ini','App/AppInfo/appicon.ico',
                'Data/profile','Data/Downloads','Other/build-info.json','Other/Launcher-Source.cs','help.html']
    if root.name != APP_ID:
        raise RuntimeError('Portable directory must match the isolated AppID')
    for path in expected:
        if not (root/path).exists():
            raise RuntimeError('Missing required package item: '+path)
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read(root/'App/AppInfo/appinfo.ini', encoding='utf-8-sig')
    if cfg.get('Details','AppID',fallback='') != APP_ID or cfg.get('Control','Start',fallback='') != 'qBittorrentEnhancedPortable.exe':
        raise RuntimeError('Incorrect isolated AppID or launcher metadata')
    help_text = (root/'help.html').read_text(encoding='utf-8')
    if '<html' not in help_text.lower() or '<body' not in help_text.lower():
        raise RuntimeError('Official engine requires valid root help.html')
    for path in ('qBittorrentEnhancedPortable.exe','App/qBittorrent/qbittorrent.exe','App/Python/python.exe'):
        with (root/path).open('rb') as binary:
            magic = binary.read(2)
        if magic != b'MZ':
            raise RuntimeError('Invalid Windows executable: '+path)
    icon=(root/'App/AppInfo/appicon.ico').read_bytes()
    if len(icon)<100 or icon[:4]!=b'\0\0\1\0':
        raise RuntimeError('Missing original multi-resolution icon')
    if any(f.is_file() for f in (root/'Data').rglob('*')):
        raise RuntimeError('Data must be empty of user files on upgrades')
    source=(root/'Other/Launcher-Source.cs').read_text(encoding='utf-8')
    if 'Search\\pythonExecutablePath' not in source or '--portable-self-test' not in source:
        raise RuntimeError('Missing bundled Python configuration in portable launcher')
    print('PASS: full program, original icon, embedded Python, empty update-safe Data, native launcher')


def pack(root, output):
    root=Path(root).resolve()
    verify(root)
    output=Path(output).resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for item in sorted(root.rglob('*')):
            name=item.relative_to(root.parent).as_posix()
            if item.is_dir():
                z.writestr(name+'/',b'')
            elif item.is_file():
                z.write(item,name)
    with zipfile.ZipFile(output) as z:
        if z.testzip() is not None or not all(n.startswith(APP_ID + '/') for n in z.namelist()):
            raise RuntimeError('ZIP integrity or root directory validation failed')
    print('Final portable ZIP:',output,'size',output.stat().st_size)


if __name__=='__main__':
    import sys
    pack(sys.argv[1],sys.argv[2])
