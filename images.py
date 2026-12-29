"""Export an explicit list of published screenshots, never local SD contents."""
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parent
images = root / 'docs/images'
images.mkdir(parents=True, exist_ok=True)
sources = {
    'BinDeck': {name: 'screens/' + name for name in (
        'deckduo', 'home-ru', 'deck-launch', 'deck-verify', 'remote', 'remote-ru',
        'store', 'store-ru', 'language', 'install', 'pair', 'clock', 'manual', 'wifi',
        'remote-home', 'deck-library', 'sa-ru', 'san-andreas', 'vice', 'roulette',
        'downloading', 'installed', 'gallery')},
    'Vice-City-Cardputer-ADV': {
        'vice-city': 'Cardputer/screens/04-drive',
        'police': 'Cardputer/screens/10-siren',
        'motorcycle': 'Cardputer/screens/12-bike'},
    'Cardputer-Ports': {
        'san-andreas-game': 'SA-State/screens/freddy',
        'roulette-game': 'BR3D-ADV/screens/full',
        'geometry-dash': 'GD-ADV-project/screens/ship',
        **{'gd-'+key: 'GD-ADV-project/screens/'+key for key in
           ('gd-ru', 'search-ru', 'name', 'results', 'added', 'newplay', 'news')},
        'fr-legends': 'FRL-ADV-V7/FRL-ADV/device/steer',
        'wheelie': 'Wheelie-ADV/wheelie'}
}
for repo, files in sources.items():
    for name, path in files.items():
        data = subprocess.check_output(['git', 'show', 'HEAD:' + path + '.png'], cwd=root.parent / repo)
        assert data.startswith(b'\x89PNG\r\n\x1a\n')
        (images / (name + '.png')).write_bytes(data)
