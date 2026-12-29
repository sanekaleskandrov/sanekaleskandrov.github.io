"""Export an explicit list of published screenshots, never local SD contents."""
from pathlib import Path
import subprocess
import zipfile

root = Path(__file__).resolve().parent
images = root / 'docs/images'
images.mkdir(parents=True, exist_ok=True)
sources = {
    'BinDeck': {name: 'screens/' + name for name in (
        'deckduo', 'home-ru', 'remote', 'remote-ru', 'media', 'media-ru',
        'store', 'store-ru', 'store-wc', 'store-frl', 'store-gd', 'language', 'install', 'pair', 'clock', 'manual', 'wifi',
        'remote-home', 'sa-ru', 'san-andreas', 'vice', 'roulette',
        'downloading', 'installed', 'gallery',*(lang+'home-'+game for lang in ('','ru-')
        for game in ('vc','brm','frl','wc','gd','grid')))},
    'Vice-City-Cardputer-ADV': {
        'vice-city': 'Cardputer/screens/14-drive',
        'police': 'Cardputer/screens/09-police',
        'motorcycle': 'Cardputer/screens/13-bike-ride'}
}
for repo, files in sources.items():
    for name, path in files.items():
        data = subprocess.check_output(['git', 'show', 'HEAD:' + path + '.png'], cwd=root.parent / repo)
        assert data.startswith(b'\x89PNG\r\n\x1a\n')
        (images / (name + '.png')).write_bytes(data)

# Package only the approved store assets in their actual FAT32 locations.
for archive, stem, folder, files in (
    ('Wheelie-Challenge','WC-RAM','Firmware',['WC169.PAK']),
    ('FR-Legends','FRL-RAM','Firmware',['FRL217.PAK']),
    ('Geometry-Dash','GD-RAM','GDADV',['ICONS.DAT','RAMDATA.DAT']),
):
    with zipfile.ZipFile(root/'docs/downloads'/(archive+'.zip'),'w') as bundle:
        entries = {f'Firmware/{stem}.BIN':stem+'.BIN'}
        entries.update({folder+'/'+name:stem+'/'+name for name in files})
        for dst, src in entries.items():
            data = subprocess.check_output(['git','show','HEAD:store/v2/'+src],cwd=root.parent/'Cardputer-Ports')
            bundle.writestr(zipfile.ZipInfo(dst,(2026,12,29,0,0,0)),data,zipfile.ZIP_DEFLATED)
