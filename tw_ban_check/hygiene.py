"""Scan a project tree for export hygiene.

A public checkout has a real .git directory. NUL bytes there are normal.
A symlink still fails, including a symlink named .git. A NUL byte in a
project file still fails.
"""

import os


def scan(root="."):
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = [
            name
            for name in dirnames
            if not (
                name == ".git"
                and not os.path.islink(os.path.join(dirpath, name))
            )
        ]
        if "__pycache__" in dirnames:
            return "pycache"
        for name in dirnames + filenames:
            path = os.path.join(dirpath, name)
            if os.path.islink(path):
                return "symlink"
        for name in filenames:
            path = os.path.join(dirpath, name)
            if os.path.islink(path):
                continue
            with open(path, "rb") as handle:
                data = handle.read()
            if b"\x00" in data:
                return "nul"
            try:
                data.decode("utf-8")
            except UnicodeDecodeError:
                return "utf8"
    return None
