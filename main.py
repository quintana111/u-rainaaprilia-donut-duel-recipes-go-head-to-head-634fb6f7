"""Donut Duel entry: write the locked Classic Glazed Yeast Donuts recipe.

Contract: the program writes ENTRY_TEXT (UTF-8, 1-1000 characters, no
trailing newline) to the resolved output path.

Output-path resolution order:
  1. MAKEFUN_OUTPUT_DIR (if set and non-blank): <dir>/entry.txt
  2. OUTPUT_PATH (if set and non-blank): used verbatim
  3. argv[1] / argv[2] (skipping the script's own path): a directory
     yields <dir>/entry.txt, otherwise the path itself
  4. default: /output/entry.txt

Safety: the program never overwrites its own source file, never writes
into an existing directory, and verifies the written bytes after writing.
"""

import os
import sys

ENTRY_TEXT = """Classic Glazed Yeast Donuts

Dough: 500 g bread flour, 75 g sugar, 7 g instant yeast, 10 g salt, 2 eggs, 200 ml warm whole milk, 60 g soft butter.
Glaze: 200 g icing sugar, 60 ml milk, 1 tsp vanilla extract, pinch of salt.

1. Mix flour, sugar, yeast and salt. Add eggs and warm milk; knead 8 minutes until smooth and elastic.
2. Knead in the butter, 5 minutes more, until the dough is soft and only slightly tacky.
3. Cover and rise 1 hour in a warm place until doubled in size.
4. Roll to 1.5 cm thick. Cut 8 cm rings with a 3 cm hole. Rest 30 minutes until puffy.
5. Heat oil to 175°C. Fry 60-90 seconds per side until deep golden. Drain on paper.
6. Whisk the glaze ingredients until smooth. Dip each warm donut, then rest 10 minutes to set."""


def resolve_output_path():
    makefun_dir = (os.environ.get("MAKEFUN_OUTPUT_DIR") or "").strip()
    if makefun_dir:
        return os.path.join(makefun_dir, "entry.txt")

    output_path = (os.environ.get("OUTPUT_PATH") or "").strip()
    if output_path:
        return output_path

    script_path = os.path.abspath(sys.argv[0]) if sys.argv else ""
    for arg in sys.argv[1:3]:
        if not arg:
            continue
        if os.path.abspath(arg) == script_path:
            continue
        if os.path.isdir(arg):
            return os.path.join(arg, "entry.txt")
        if arg.endswith("/") or arg.endswith(os.sep):
            return os.path.join(arg, "entry.txt")
        # A path that does not exist yet: treat it as a directory when it
        # has no file extension, otherwise treat it as a file path.
        if not os.path.exists(arg):
            base = os.path.basename(arg)
            if "." not in base:
                return os.path.join(arg, "entry.txt")
        return arg

    return "/output/entry.txt"


def main():
    if not ENTRY_TEXT:
        raise ValueError("entry text is empty")
    path = resolve_output_path()
    # Guard: never overwrite this program's own source file, even when the
    # output path reaches it through a symlink.
    if os.path.realpath(path) == os.path.realpath(__file__):
        raise ValueError("output path must not be the program itself")
    # Guard: the output path must be a file, not an existing directory.
    if os.path.isdir(path):
        raise ValueError("output path is an existing directory")
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY_TEXT)
    # Verify: the bytes on disk must match the entry text exactly.
    with open(path, "rb") as f:
        written = f.read()
    if written != ENTRY_TEXT.encode("utf-8"):
        raise ValueError("written bytes do not match the entry text")


if __name__ == "__main__":
    main()
