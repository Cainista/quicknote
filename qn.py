#!/usr/bin/env python3
# QUICKNOTE - CLI para notas rápidas, archivado, renumeración y búsqueda
# Autor: ChatGPT
# Fecha: 2025-12-04
 
# ======================================================
# IMPORTS
# ======================================================
import argparse
import json
from datetime import datetime
from pathlib import Path

# ======================================================
# STORAGE (sistema híbrido)
# ======================================================
PWD = Path.cwd()
HOME = Path.home()

PWD_NOTES = PWD / "apuntes.json"
HOME_NOTES = HOME / "apuntes.json"

if PWD_NOTES.exists():
    NOTES_FILE = PWD_NOTES
else:
    NOTES_FILE = HOME_NOTES

# ======================================================
# DATA I/O
# ======================================================
def load_notes():
    if NOTES_FILE.exists():
        try:
            return json.loads(NOTES_FILE.read_text(encoding="utf-8"))
        except:
            return []
    return []

def save_notes(notes):
    NOTES_FILE.write_text(json.dumps(notes, indent=2, ensure_ascii=False), encoding="utf-8")

# ======================================================
# OPERACIONES
# ======================================================
def add_note(text, tags):
    tags = [t.lower() for t in tags]
    notes = load_notes()
    next_id = (max([n["id"] for n in notes]) + 1) if notes else 1

    notes.append({
        "id": next_id,
        "text": text,
        "tags": tags,
        "date": datetime.now().isoformat(timespec="seconds")
    })
    save_notes(notes)
    print(f"Nota agregada (ID {next_id}) ✔️")

def list_notes(full):
    notes = load_notes()
    if not notes:
        print("No hay notas.")
        return

    for n in notes:
        print("---")
        if full:
            print(f"ID: {n['id']}")
            print(f"Fecha: {n['date']}")
            print(f"Tags: {' '.join('#'+t for t in n['tags'])}")
            print("Texto:")
            print(n["text"])
        else:
            print(" ".join("#"+t for t in n["tags"]))
            print(n["text"])

def delete_note(nid):
    notes = load_notes()
    new_list = [n for n in notes if n["id"] != nid]
    if len(new_list) == len(notes):
        print("ID no encontrado.")
        return
    save_notes(new_list)
    print(f"Nota {nid} eliminada ✔️")

def edit_note(nid, text):
    notes = load_notes()
    found = False
    for n in notes:
        if n["id"] == nid:
            n["text"] = text
            found = True
    if not found:
        print("ID no encontrado.")
        return
    save_notes(notes)
    print(f"Nota {nid} editada ✔️")

def search_text(q):
    q = q.lower()
    notes = load_notes()
    found = 0
    for n in notes:
        if q in n["text"].lower():
            print("---")
            print(" ".join("#"+t for t in n["tags"]))
            print(n["text"])
            found += 1
    if found == 0:
        print("No se encontraron coincidencias.")

def search_tag(tag):
    tag = tag.lower()
    notes = load_notes()
    found = 0
    for n in notes:
        if tag in n["tags"]:
            print("---")
            print(" ".join("#"+t for t in n["tags"]))
            print(n["text"])
            found += 1
    if found == 0:
        print("No hay notas con ese tag.")

def renum():
    notes = load_notes()
    for idx, n in enumerate(notes, start=1):
        n["id"] = idx
    save_notes(notes)
    print("Notas renumeradas ✔️")

# ======================================================
# HELP TEXT
# ======================================================
HELP_TEXT = """
QuickNote – comandos disponibles:

  add TEXT         Agrega una nota
  list [--full]    Lista notas
  delete ID        Borra una nota
  edit ID TEXT     Edita una nota
  search TEXT      Busca por texto
  tag TAG          Filtra por tag
  renum            Renumera IDs
  help             Muestra esta ayuda

Auto-add:
  qn.py -t tag "texto"
"""

# ======================================================
# PARSER TOTALMENTE ESTABLE
# ======================================================
def main():
    import sys

    COMMANDS = {"add","list","delete","edit","search","tag","renum","help"}

    # ---------- 1) PARSER MAESTRO ----------
    
    print("DEBUG argv (raw):", sys.argv)    ########## DEBUG ##########

    master = argparse.ArgumentParser(add_help=False)
    master.add_argument("-t", "--tag", action="append", default=[])
    master.add_argument("rest", nargs="*")
    args, _ = master.parse_known_args()

    ########## DEBUG ##########
    args, remaining = master.parse_known_args()
    print("DEBUG master args:", args)
    print("DEBUG master remaining:", remaining)
    ########## DEBUG ##########
    


    tags = args.tag
    rest = args.rest

    COMMANDS = {"add","list","delete","edit","search","tag","renum","help"}

    # Caso 1 — auto-add:
    #   qn.py -t work "hola mundo"
    #   qn.py "nota sin tags"
    # Se activa si NO hay comando válido en rest[0]
    if rest and rest[0] not in COMMANDS:
        text = " ".join(rest)
        add_note(text, tags)
        return

    # MODIFICACION: separar rest en cmd y args_for_cmd
    # Caso 2 — sí hay comando → separar el comando y sus argumentos
    if rest:
        cmd = rest[0]
        args_for_cmd = rest[1:]
    else:
        cmd = None
        args_for_cmd = []

    ################################################
    # DEBUGGING INFO
    import sys, traceback
    # debug: estado antes de parsear
    print("DEBUG pre-parse:")
    print(f"  sys.argv     = {sys.argv!r}")
    print(f"  rest         = {rest!r}")
    print(f"  cmd          = {cmd!r}")
    print(f"  args_for_cmd = {args_for_cmd!r}")
    print("-" * 60)


    # ---------- 2) SUBPARSERS AISLADOS ----------
    parser = argparse.ArgumentParser()
    subs = parser.add_subparsers(dest="cmd")

    p_add = subs.add_parser("add")
    p_add.add_argument("text")
    p_add.add_argument("-t","--tag", action="append", default=[])

    p_list = subs.add_parser("list")
    p_list.add_argument("--full", action="store_true")

    p_del = subs.add_parser("delete")
    p_del.add_argument("id", type=int)

    p_edit = subs.add_parser("edit")
    p_edit.add_argument("id", type=int)
    p_edit.add_argument("text")

    p_search = subs.add_parser("search")
    p_search.add_argument("text")

    p_tag = subs.add_parser("tag")
    p_tag.add_argument("tag")

    subs.add_parser("renum")
    subs.add_parser("help")

    ################################################
    # DEBUGGING INFO
    #    parsed = parser.parse_args(parts)
    try:
        parsed = parser.parse_args([cmd] + args_for_cmd)
        print("DEBUG to subparser:", [cmd] + args_for_cmd)  ########## DEBUG ##########

    except SystemExit as e:
        # argparse llama a sys.exit() en errores -> SystemExit
        print("DEBUG: argparse called SystemExit (likely a usage/error).")
        print(f"  SystemExit.code = {e.code!r}")
        # mostrar stack y lo que se intentó parsear
        import traceback
        traceback.print_stack()
        print("DEBUG attempted args passed to parser:", [cmd] + args_for_cmd)
        # re-raise si quieres que el programa termine igual, o return para continuar
        raise
    except Exception as e:
        print("DEBUG: parse_args raised exception:", repr(e))
        import traceback
        traceback.print_exc()
        raise

    # debug: parse succeeded
    print("DEBUG post-parse:")
    print(f"  parsed Namespace = {parsed!r}")
    print(f"  parsed as dict   = {vars(parsed)!r}")
    print("-" * 60)


    # ---------- 3) DISPATCH ----------
    if parsed.cmd == "help":
        print(HELP_TEXT)
        return

    if parsed.cmd == "add":
        add_note(parsed.text, tags + parsed.tag)
        return

    if parsed.cmd == "list":
        list_notes(parsed.full)
        return

    if parsed.cmd == "delete":
        delete_note(parsed.id)
        return

    if parsed.cmd == "edit":
        edit_note(parsed.id, parsed.text)
        return

    if parsed.cmd == "search":
        search_text(parsed.text)
        return

    if parsed.cmd == "tag":
        search_tag(parsed.tag)
        return

    if parsed.cmd == "renum":
        renum()
        return

if __name__ == "__main__":
    main()


