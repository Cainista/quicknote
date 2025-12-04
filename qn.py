#!/usr/bin/env python3
# QUICKNOTE - CLI para notas rápidas, archivado, renumeración y búsqueda

from __future__ import annotations
import argparse
import json
import os
import sys
import tempfile
import uuid
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from getpass import getpass
from pathlib import Path
from typing import List, Optional

# Opcional: cifrado
try:
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes
    import base64
    CRYPTO_AVAILABLE = True
except:
    CRYPTO_AVAILABLE = False

# Lock de archivo
try:
    from filelock import FileLock
    FILELOCK_AVAILABLE = True
except:
    FILELOCK_AVAILABLE = False

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

NOTES_FILE = DATA_DIR / "apuntes.json"
ARCHIVE_FILE = DATA_DIR / "archive.json"

LOCK_SUFFIX = ".lock"
BACKUP_SUFFIX = ".bak"
ENC = "utf-8"


# ----------------------------
# Modelo de dato
# ----------------------------
@dataclass
class Note:
    id: str
    seq: int
    timestamp: str
    tags: List[str]
    text: str

def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat()


# ----------------------------
# Utilidades de escritura
# ----------------------------
def atomic_write(path: Path, data: bytes):
    d = path.parent
    d.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp_note_", dir=str(d))
    with os.fdopen(fd, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    try: os.chmod(path, 0o600)
    except: pass


def acquire_lock(path: Path):
    if FILELOCK_AVAILABLE:
        return FileLock(str(path))
    class Dummy:
        def __enter__(self): return self
        def __exit__(self, *args): pass
    return Dummy()


# ----------------------------
# Carga y guardado
# ----------------------------
def load_notes(path: Path) -> List[Note]:
    if not path.exists():
        return []
    lockfile = path.with_suffix(path.suffix + LOCK_SUFFIX)
    with acquire_lock(lockfile):
        raw = path.read_bytes()
    arr = json.loads(raw.decode(ENC))
    return [Note(**x) for x in arr]


def save_notes(path: Path, notes: List[Note]):
    raw = json.dumps([asdict(n) for n in notes], indent=2, ensure_ascii=False).encode(ENC)
    lockfile = path.with_suffix(path.suffix + LOCK_SUFFIX)
    with acquire_lock(lockfile):
        if path.exists():
            try:
                path.replace(path.with_suffix(path.suffix + BACKUP_SUFFIX))
            except:
                pass
        atomic_write(path, raw)


# ----------------------------
# Comandos
# ----------------------------
def cmd_add(args):
    notes = load_notes(NOTES_FILE)
    seq = (max([n.seq for n in notes]) + 1) if notes else 1

    note = Note(
        id=str(uuid.uuid4()),
        seq=seq,
        timestamp=now_iso(),
        tags=[t.lower() for t in (args.tags or [])],   # 🔥 tags siempre minúsculas
        text=args.text.strip(),
    )

    notes.append(note)
    save_notes(NOTES_FILE, notes)
    print(f"👍 Nota #{note.seq} guardada → {note.text}")


def cmd_list(args):
    notes = load_notes(NOTES_FILE)
    for n in notes:
        print("-" * 40)
        print(f"#{n.seq}")
        print(f"Fecha: {n.timestamp}")
        print(f"Tags: {', '.join(n.tags)}")
        print(f"{n.text}")
    print(f"\nTotal: {len(notes)} notas")


def cmd_delete(args):
    notes = load_notes(NOTES_FILE)
    found = [n for n in notes if n.seq == args.seq]
    if not found:
        print(f"No existe nota #{args.seq}")
        return
    notes = [n for n in notes if n.seq != args.seq]
    save_notes(NOTES_FILE, notes)
    print(f"🗑️ Nota #{args.seq} eliminada definitivamente.")


def cmd_archive(args):
    notes = load_notes(NOTES_FILE)
    archive = load_notes(ARCHIVE_FILE)

    target = args.seq
    match = [n for n in notes if n.seq == target]
    if not match:
        print(f"No existe nota #{target}")
        return

    note = match[0]

    # mover
    notes = [n for n in notes if n.seq != target]
    archive.append(note)

    save_notes(NOTES_FILE, notes)
    save_notes(ARCHIVE_FILE, archive)

    print(f"📦 Nota #{target} archivada.")


def cmd_search(args):
    notes = load_notes(NOTES_FILE)
    q = args.text.lower()
    results = [n for n in notes if q in n.text.lower()]
    if not results:
        print("No se encontraron coincidencias.")
        return
    for n in results:
        print(f"#{n.seq} → {n.text}")


def cmd_tag(args):
    notes = load_notes(NOTES_FILE)
    tag = args.tag.lower()
    results = [n for n in notes if tag in n.tags]
    if not results:
        print(f"No hay notas con el tag '{tag}'")
        return
    for n in results:
        print(f"#{n.seq} [{','.join(n.tags)}] {n.text}")


def cmd_renum(args):
    notes = load_notes(NOTES_FILE)
    notes_sorted = sorted(notes, key=lambda n: n.timestamp)

    for i, n in enumerate(notes_sorted, start=1):
        n.seq = i

    save_notes(NOTES_FILE, notes_sorted)
    print("🔢 Renumeración completa.")


# ----------------------------
# Parser
# ----------------------------
def build():
    p = argparse.ArgumentParser(description="QuickNote CLI")
    sub = p.add_subparsers(dest="cmd")

    # add
    a = sub.add_parser("add")
    a.add_argument("-t", "--tag", dest="tags", action="append")
    a.add_argument("text")
    a.set_defaults(func=cmd_add)

    # list
    l = sub.add_parser("list")
    l.set_defaults(func=cmd_list)

    # delete
    d = sub.add_parser("delete")
    d.add_argument("seq", type=int)
    d.set_defaults(func=cmd_delete)

    # archive
    ar = sub.add_parser("archive")
    ar.add_argument("seq", type=int)
    ar.set_defaults(func=cmd_archive)

    # search
    s = sub.add_parser("search")
    s.add_argument("text")
    s.set_defaults(func=cmd_search)

    # tag
    tg = sub.add_parser("tag")
    tg.add_argument("tag")
    tg.set_defaults(func=cmd_tag)

    # renum
    r = sub.add_parser("renum")
    r.set_defaults(func=cmd_renum)

    return p


def main():
    parser = build()

    # comportamiento por defecto → add
    if len(sys.argv) == 1:
        print("Modo rápido: escribe tu nota:")
        text = input("> ").strip()
        sys.argv = [sys.argv[0], "add", text]

    args = parser.parse_args()

    if not hasattr(args, "func"):
        parser.print_help()
        sys.exit(0)

    args.func(args)


if __name__ == "__main__":
    main()
