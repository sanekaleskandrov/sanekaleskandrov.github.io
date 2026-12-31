"""Export an explicit list of published screenshots, never local SD contents."""
from pathlib import Path
import subprocess
import sys
import zipfile
from hashlib import sha256
from build import recent_games

root = Path(__file__).resolve().parent
images = root / 'docs/images'
images.mkdir(parents=True, exist_ok=True)
sources = {
    'BinDeck': {name: 'screens/' + name for name in (
        'deckduo', 'home-ru', 'remote', 'remote-ru', 'media', 'media-ru',
        'store', 'store-ru', 'store-wc', 'store-frl', 'store-gd', 'store-postal', 'store-postal-ru', 'language', 'install', 'pair', 'clock', 'manual', 'wifi',
        'remote-home', 'sa-ru', 'san-andreas', 'vice', 'roulette',
        'downloading', 'installed', 'gallery',*(lang+'home-'+game for lang in ('','ru-')
        for game in ('vc','brm','frl','wc','gd','postal','grid')))},
    'Vice-City-Cardputer-ADV': {
        'vice-city': 'Cardputer/screens/14-drive',
        'police': 'Cardputer/screens/09-police',
        'motorcycle': 'Cardputer/screens/13-bike-ride'},
    'Cardputer-Ports': {
        **{f'{stem}-{view}': f'store/screens/{stem}-{view}' for stem,_ in recent_games
           for view in ('home','store')},
        'update-progress': 'store/screens/update-progress',
        'apps': 'store/v2/apps/screens/apps',
        'telegram': 'store/v2/apps/screens/telegram'},
}
for repo, files in sources.items():
    for name, path in files.items():
        data = subprocess.check_output(['git', 'show', 'HEAD:' + path + '.png'], cwd=root.parent / repo)
        assert data.startswith(b'\x89PNG\r\n\x1a\n')
        (images / (name + '.png')).write_bytes(data)

if sys.argv[1:] == ['--screens-only']:
    sys.exit(0)

def store_file(name):
    return subprocess.check_output(['git','show','HEAD:store/v2/'+name],cwd=root.parent/'Cardputer-Ports')

# Create a new profile from the public format, never from a player's card.
seed = b''.join(b'POSTAL-ADV01'+bytes([i])+bytes(499) for i in range(2))
postal = {name:(int(n),h) for name,n,h,mode in
          (line.split('|') for line in store_file('POSTAL.TXT').decode('ascii').splitlines())}
assert set(postal)=={'ART.BIN','CAST.BIN','FX.BIN','MAPS.BIN','SCRIPT.BIN','SOUND.PCM','GAME.SAV'}

# Package only the approved store assets in their actual FAT32 locations.
for archive, stem, folder, files in (
    ('POSTAL-Plus','POSTAL','Games/P1',postal),
    ('Wheelie-Challenge','WC-RAM','Firmware',['WC169.PAK']),
    ('FR-Legends','FRL-RAM','Firmware',['FRL217.PAK']),
    ('Geometry-Dash','GD-RAM','GDADV',['ICONS.DAT','RAMDATA.DAT']),
):
    with zipfile.ZipFile(root/'docs/downloads'/(archive+'.zip'),'w') as bundle:
        entries = {f'Firmware/{stem}.BIN':stem+'.BIN'}
        entries.update({folder+'/'+name:stem+'/'+name for name in files})
        for dst, src in entries.items():
            data = seed if src=='POSTAL/GAME.SAV' else store_file(src)
            if src.startswith('POSTAL/'):
                assert (len(data),sha256(data).hexdigest())==postal[Path(src).name]
            bundle.writestr(zipfile.ZipInfo(dst,(2026,12,29,0,0,0)),data,zipfile.ZIP_DEFLATED)
