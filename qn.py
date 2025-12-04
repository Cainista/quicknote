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
import sys

# ======================================================
# STORAGE (HOME O PWD)
# ======================================================
PWD = Path.cwd()
HOME = Path.home()

PWD_NOTES = PWD / "apuntes.json"
HOME_NOTES = HOME / "apuntes.json"

NOTES_FILE = PWD_NOTES if PWD_NOTES.exists() else HOME_NOTES


# ======================================================
# DATA I/O
# ======================================================
def load_notes():
    if NOTES_FILE.exists():
        try:
            data = json.loads(NOTES_FILE.read_text(encoding="utf-8"))
            for n in data:
                try:
                    n["id"] = int(n["id"])
                except:
                    n["id"] = 0
            return data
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
    next_id = (max(n["id"] for n in notes) + 1) if notes else 1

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

    # renumber
    for idx, n in enumerate(new_list, start=1):
        n["id"] = idx

    save_notes(new_list)
    print(f"Nota {nid} eliminada ✔️")

# ======================================================
# EDIT NOTE (DESHABILITADO POR AHORA)
# ======================================================
# def edit_note(nid, text):
#     notes = load_notes()
#     found = False
#     for n in notes:
#         if n["id"] == nid:
#             n["text"] = text
#             found = True

#     if not found:
#         print("ID no encontrado.")
#         return

#     save_notes(notes)
#     print(f"Nota {nid} editada ✔️")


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
# HELP
# ======================================================
HELP_TEXT = """
QuickNote – comandos disponibles:

  add TEXT         Agrega una nota
  list [--full]    Lista notas
  delete ID        Borra una nota
  search TEXT      Busca por texto
  tag TAG          Filtra por tag
  renum            Renumera IDs
  help             Muestra esta ayuda

Auto-add:
  qn.py -t tag "texto"
"""


# ======================================================
# PARSER ROBUSTO Y ESTABLE
# ======================================================
def main():
    COMMANDS = {"add","list","delete","search","tag","renum","help"}

    # ----------- MASTER PARSER: SOLO FLAGS GLOBALES -----------
    master = argparse.ArgumentParser(add_help=False)
    master.add_argument("-t", "--tag", action="append", default=[])

    master_args, remaining = master.parse_known_args()
    global_tags = master_args.tag

    # ----------- AUTO-ADD -----------
    if remaining and remaining[0] not in COMMANDS:
        text = " ".join(remaining)
        add_note(text, global_tags)
        return

    if not remaining:
        print("Usa: qn.py help")
        return

    # ----------- SUBCOMMAND PARSER -----------
    parser = argparse.ArgumentParser()
    subs = parser.add_subparsers(dest="cmd")

    p_add = subs.add_parser("add")
    p_add.add_argument("text")
    p_add.add_argument("-t","--tag", action="append", default=[])

    p_list = subs.add_parser("list")
    p_list.add_argument("--full", action="store_true")

    p_del = subs.add_parser("delete")
    p_del.add_argument("id", type=int)

    ##########################################
    # DESHABILITADO POR AHORA
    ##########################################
    # p_edit = subs.add_parser("edit")
    # p_edit.add_argument("id", type=int)
    # p_edit.add_argument("text")

    p_search = subs.add_parser("search")
    p_search.add_argument("text")

    p_tag = subs.add_parser("tag")
    p_tag.add_argument("tag")

    subs.add_parser("renum")
    subs.add_parser("help")

    parsed = parser.parse_args(remaining)

    # ----------- DISPATCH -----------
    if parsed.cmd == "help":
        print(HELP_TEXT)
        return

    if parsed.cmd == "add":
        tags = (parsed.tag or []) + global_tags
        add_note(parsed.text, tags)
        return

    if parsed.cmd == "list":
        list_notes(parsed.full)
        return

    if parsed.cmd == "delete":
        delete_note(parsed.id)
        return

    ##########################################
    # DESHABILITADO POR AHORA
    ##########################################
    # if parsed.cmd == "edit":
    #     edit_note(parsed.id, parsed.text)
    #     return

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
