#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Copy web/fm1backup.js into web/editor.html, so the editor's backup works when the page is opened from a file
(Chrome refuses import() of a module from file://: "Failed to fetch dynamically imported module").
  python3 web/inline_backup.py           rewrite the block in editor.html
  python3 web/inline_backup.py --check   fail if editor.html's copy is out of date (the test suite runs this)"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEGIN = "/* BEGIN fm1backup.js: copied by web/inline_backup.py (the editor then works opened from a file). Do not edit. */"
END = "/* END fm1backup.js */"


def block():
    src = (HERE / "fm1backup.js").read_text(encoding="utf-8")
    names = re.findall(r"^export\s+(?:async\s+)?(?:const|function|class)\s+([A-Za-z_$][\w$]*)", src, flags=re.M)
    body = re.sub(r"^import .*?;\n", "", re.sub(r"^export\s+", "", src, flags=re.M), flags=re.M)
    return (f"{BEGIN}\nconst FM1BACKUP = (() => {{\n{body.rstrip()}\nreturn {{ {', '.join(names)} }};\n}})();\n{END}\n"
            "const backupModule = async () => FM1BACKUP;")


def main():
    ed = HERE / "editor.html"
    html = ed.read_text(encoding="utf-8")
    want = block()
    if BEGIN in html:
        a = html.index(BEGIN)
        b = html.index("const backupModule = async () => FM1BACKUP;", a) + len("const backupModule = async () => FM1BACKUP;")
        new = html[:a] + want + html[b:]
    else:
        old = 'const backupModule = () => import("./fm1backup.js");'
        if html.count(old) != 1:
            raise SystemExit("editor.html: the backupModule line is not where inline_backup.py expects it")
        new = html.replace(old, want)
    if "--check" in sys.argv:
        if new != html:
            raise SystemExit("web/editor.html's copy of fm1backup.js is out of date: run python3 web/inline_backup.py")
        print("editor.html: fm1backup.js copy up to date")
        return
    if new != html:
        ed.write_text(new, encoding="utf-8")
    print("editor.html: fm1backup.js copied in")


main()
