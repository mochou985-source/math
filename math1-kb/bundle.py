#!/usr/bin/env python3
"""Use the exact bundled archive without a user-managed Markdown file."""
from contextlib import contextmanager
import gzip
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
PARTS = tuple(ROOT / f"corpus-{n:02}.part" for n in range(1, 10))
DIGEST = "13f846d0a1a25e61b291a33541303bb1bb17f5987cd2408245375003e635302e"
SIZE = 110_926_280

@contextmanager
def bundled_source():
    with tempfile.TemporaryDirectory(prefix="math1-kb-") as folder:
        path = Path(folder) / "math1-kb.md"
        digest = hashlib.sha256()
        size = 0
        with tempfile.TemporaryFile() as packed:
            for part in PARTS:
                with part.open("rb") as piece:
                    while chunk := piece.read(1 << 20):
                        packed.write(chunk)
            packed.seek(0)
            with gzip.GzipFile(fileobj=packed, mode="rb") as src, path.open("wb") as out:
                while chunk := src.read(1 << 20):
                    size += len(chunk)
                    if size > SIZE:
                        raise ValueError("内置知识库的大小校验失败")
                    digest.update(chunk)
                    out.write(chunk)
        if size != SIZE or digest.hexdigest() != DIGEST:
            raise ValueError("内置知识库的完整性校验失败，请重新安装 Skill")
        yield path

def main():
    try:
        with bundled_source() as path:
            return subprocess.call([sys.executable, str(ROOT / "scripts/query.py"),
                                    "--kb", str(path), *sys.argv[1:]])
    except (OSError, ValueError, EOFError) as error:
        print(f"不能打开内置题库：{error}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
