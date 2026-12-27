"""Writes down every file of the repo that this program opens. arm/noted.py starts scripts so; sitecustomize.py loads this in each of them and in every program that they start."""

import os
import sys

NOTES = os.open(os.path.join(os.environ["NOTED"], f"{os.getpid()}.txt"), os.O_WRONLY | os.O_CREAT | os.O_APPEND)
WRITES = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
told = set()


def heard(event, about):
    if event == "open" and isinstance(about[0], (str, bytes)):
        path, mode, flags = about
        writes = bool(set(mode) & set("wax+")) if isinstance(mode, str) else bool((flags or 0) & WRITES)
    elif event == "os.rename":
        path, writes = about[1], True
    else:
        return
    line = f"{'wrote' if writes else 'read'} {os.path.abspath(os.fsdecode(path))}\n"
    if line not in told:                                # at once, as a program that works beside others may be ended without a word
        told.add(line)
        os.write(NOTES, line.encode("utf-8", "replace"))


sys.addaudithook(heard)
