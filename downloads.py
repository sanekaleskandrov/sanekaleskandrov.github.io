"""Export the published Signal Grid package, without reading any local game data."""
from hashlib import sha256
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parent
repo = root.parent / 'Cardputer-Ports'
out = root / 'docs/downloads'
out.mkdir(exist_ok=True)


def published(path):
    return subprocess.check_output(['git', 'show', 'HEAD:store/v2/' + path], cwd=repo)


def check(data, size, digest):
    if len(data) != int(size) or sha256(data).hexdigest() != digest:
        raise ValueError('Catalogue mismatch')


rows = published('index.txt').decode('ascii').splitlines()[1:]
row, = [line.split('|') for line in rows if line.startswith('GRID|')]
app = published('GRID.BIN')
check(app, row[3], row[4])
manifest = published('GRID.TXT')
if sha256(manifest).hexdigest() != row[7]:
    raise ValueError('Manifest mismatch')
name, size, digest, mode = manifest.decode('ascii').strip().split('|')
if (name, mode) != ('BOARDS.DAT', 'G') or size != row[6]:
    raise ValueError('Review the new package layout')
boards = published('GRID/BOARDS.DAT')
check(boards, size, digest)
with ZipFile(out/'Signal-Grid.zip', 'w') as archive:
    for path, data in [('Firmware/GRID.BIN', app), ('Games/GRID/BOARDS.DAT', boards)]:
        archive.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED)
