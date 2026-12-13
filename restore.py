"""Reassemble split archives, verify every member, and restore the simulation files."""
import argparse
import hashlib
import io
from pathlib import Path
import zipfile

root = Path(__file__).resolve().parent
data = root / 'data'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check', action='store_true', help='Verify in memory without writing files')
options = parser.parse_args()
expected = {name: digest for digest, name in (line.split('  ', 1) for line in (data / 'extracted.sha256').read_text(encoding='utf-8').splitlines())}
seen = set()
archives = sorted(data.glob('*.zip')) + sorted(data.glob('*.zip.001'))
for first in archives:
    if first.suffix == '.001':
        pieces = sorted(data.glob(first.stem + '.[0-9][0-9][0-9]'))
        source = io.BytesIO(b''.join(part.read_bytes() for part in pieces))
    else:
        source = first
    with zipfile.ZipFile(source) as bundle:
        for name in bundle.namelist():
            target = (root / name).resolve()
            if root not in target.parents or name not in expected or name in seen:
                raise ValueError(f'Unexpected file {name}')
            content = bundle.read(name)
            if hashlib.sha256(content).hexdigest() != expected[name]:
                raise ValueError(f'Checksum failed for {name}')
            if not options.check:
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists() and target.read_bytes() != content:
                    raise FileExistsError(f'Keep your local changes or move {name} before restoring')
                if not target.exists():
                    with target.open('xb') as f:
                        f.write(content)
            seen.add(name)
missing = set(expected) - seen
if missing:
    raise ValueError(f'Missing traces {sorted(missing)}')
print('Verified' if options.check else 'Restored and verified', len(seen), 'files')
