"""Starts a new addon from template/, the way playbook.md describes.

    python new-addon.py --addon EquipmentManagerPlus --title "Equipment Manager Plus" --slash emp ..\\wow-addon-equipmentmanagerplus

Copies template/ into the destination (which must be empty or not exist yet),
filling in the addon's names everywhere, file and folder names included:

    __ADDON__        EquipmentManagerPlus   the folder, .toc and Lua table name
    __ADDON_UPPER__  EQUIPMENTMANAGERPLUS   the slash command's global name
    __ADDON_LOWER__  equipmentmanagerplus   the deploy log's file name
    __TITLE__        Equipment Manager Plus the name players see
    __TITLE_CAPS__   EQUIPMENT MANAGER PLUS deploy.bat's and update.bat's header
    __SLASH__        emp                    the slash command, without the /
    __REPO__         wow-addon-equipmentmanagerplus (the destination folder)

Files are copied byte for byte apart from the names, so each keeps its line
endings (the .bat files need CRLF). Then: git init, add the remote, run the
tests, and follow playbook.md's "Starting a new addon".
"""
import argparse
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATE = HERE / "template"


def main():
    parser = argparse.ArgumentParser(description="Start a new WoW: Forever addon from the template.")
    parser.add_argument("--addon", required=True, help="the folder, .toc and Lua table name, e.g. EquipmentManagerPlus")
    parser.add_argument("--title", required=True, help='the name players see, e.g. "Equipment Manager Plus"')
    parser.add_argument("--slash", required=True, help="the slash command without the /, e.g. emp")
    parser.add_argument("destination", help="the new repository's folder, e.g. ..\\wow-addon-equipmentmanagerplus")
    args = parser.parse_args()

    if not re.match(r"^[A-Za-z][A-Za-z0-9]*$", args.addon):
        sys.exit("--addon must be letters and digits, starting with a letter (it's a Lua name too): %s" % args.addon)
    if not re.match(r"^[a-z][a-z0-9]*$", args.slash):
        sys.exit("--slash must be lowercase letters and digits, without the /: %s" % args.slash)
    destination = pathlib.Path(args.destination).resolve()
    if destination.exists() and any(destination.iterdir()):
        sys.exit("%s isn't empty: start the addon in a new folder." % destination)

    names = {
        "__ADDON_UPPER__": args.addon.upper(),
        "__ADDON_LOWER__": args.addon.lower(),
        "__ADDON__": args.addon,
        "__TITLE_CAPS__": args.title.upper(),
        "__TITLE__": args.title,
        "__SLASH__": args.slash,
        "__REPO__": destination.name,
    }

    def fill(text):
        for token, value in names.items():
            text = text.replace(token, value)
        return text

    count = 0
    for source in sorted(TEMPLATE.rglob("*")):
        if source.is_dir() or "__pycache__" in source.parts:
            continue
        target = destination / fill(source.relative_to(TEMPLATE).as_posix())
        target.parent.mkdir(parents=True, exist_ok=True)
        data = source.read_bytes()
        try:
            data = fill(data.decode("utf-8")).encode("utf-8")
        except UnicodeDecodeError:
            pass  # not text (a texture): copied as it is
        target.write_bytes(data)
        shutil.copymode(source, target)
        count += 1
    print("Started %s in %s (%d files)." % (args.title, destination, count))
    print("Next: cd there, then run the tests (python tests/test.py) and follow playbook.md's 'Starting a new addon'.")


if __name__ == "__main__":
    main()
