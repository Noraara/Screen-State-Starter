"""Write complete output files, including when updating a saved rules file."""

import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def write_bytes(path: str | Path, content: bytes) -> None:
    path = Path(path)
    temp_path = None
    try:
        with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            temp_path = Path(stream.name)
            stream.write(content)
        os.replace(temp_path, path)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
