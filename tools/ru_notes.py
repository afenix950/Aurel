#!/usr/bin/env python3
"""Оставляет в описании релиза только русский текст.

Читает текст из stdin. Если в нём есть раздел «Русский» (**Русский**, ### Русский или «Русский: …»),
печатает только его; если раздела нет — печатает текст без изменений.
"""
import re
import sys

OTHER = r"(?:English|O.zbekcha)"


def russian(text):
    text = text.replace("\r\n", "\n").strip()
    for pattern in (
        rf"(?:^|\n)(?:\*\*|#+ )Русский(?:\*\*)?[ \t]*\n(.*?)(?=\n(?:\*\*|#+ ){OTHER}(?:\*\*)?[ \t]*\n|\Z)",
        rf"(?:^|\n)Русский: (.*?)(?=\n+{OTHER}: |\Z)",
    ):
        m = re.search(pattern, text, re.S)
        if m and m.group(1).strip():
            return m.group(1).strip()
    return text


if __name__ == "__main__":
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(russian(sys.stdin.read()))
