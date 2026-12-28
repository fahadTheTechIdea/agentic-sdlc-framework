# Passed inline to isolated system Python. Import only the standard library
# until the entire pre-elevation archive has been verified in memory.
import hashlib
import io
import os
from pathlib import Path
import runpy
import sys
import tarfile
import tempfile
import zipfile


def extract_release(archive, expected, destination):
    data = archive.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected.lower():
        raise ValueError('Archive changed during authorization')
    stream = io.BytesIO(data)
    if zipfile.is_zipfile(stream):
        stream.seek(0)
        with zipfile.ZipFile(stream) as bundle:
            bundle.extractall(destination)
    else:
        stream.seek(0)
        with tarfile.open(fileobj=stream, mode='r:gz') as bundle:
            for member in bundle:
                if member.isdir():
                    continue
                file = destination / member.name
                if not member.isfile() or not file.resolve().is_relative_to(destination.resolve()):
                    raise ValueError('Unexpected archive entry')
                file.parent.mkdir(parents=True, exist_ok=True)
                with file.open('xb') as target:
                    target.write(bundle.extractfile(member).read())
    root, = destination.iterdir()
    return root / 'scripts/managed_hooks.py'


if __name__ == '__main__':
    # Leave the immutable runtime tree untouched, even during concurrent verification.
    base = Path(sys.executable).parent.parent if os.name == 'nt' else '/tmp'
    with tempfile.TemporaryDirectory(dir=base) as scratch:
        script = extract_release(Path(sys.argv[1]), sys.argv[2], Path(scratch))
        sys.argv = [str(script), 'install']
        runpy.run_path(str(script), run_name='__main__')
