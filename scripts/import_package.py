"""Import a PCNOS release zip into the repo's vault folder.

Usage: python3 scripts/import_package.py <release.zip> <repo_root>

Renames the vault folder to VAULT_DIR and skips the personal-record folders,
which stay outside Git. Refuses unsafe archive paths.
"""
import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pcnos_config import SOURCE_VAULT_DIR, VAULT_DIR, is_personal  # noqa: E402


def import_zip(zip_path, repo_root):
    dest_root = os.path.realpath(os.path.join(repo_root, VAULT_DIR))
    copied, skipped = 0, 0
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            name = info.filename
            if info.is_dir() or name.startswith("__MACOSX/") or name.endswith(".DS_Store"):
                continue
            parts = name.split("/")
            if parts[0] in (SOURCE_VAULT_DIR, VAULT_DIR):
                parts = parts[1:]
            rel = "/".join(parts)
            if not rel:
                continue
            if is_personal(rel):
                skipped += 1
                continue
            target = os.path.realpath(os.path.join(dest_root, rel))
            if not target.startswith(dest_root + os.sep):
                raise SystemExit("Unsafe path in archive: %r" % name)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with zf.open(info) as src, open(target, "wb") as out:
                out.write(src.read())
            copied += 1
    return copied, skipped


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    c, s = import_zip(sys.argv[1], sys.argv[2])
    print("Imported %d files into '%s'; left out %d personal-record files." % (c, VAULT_DIR, s))
