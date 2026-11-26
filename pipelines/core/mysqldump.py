"""Minimal MySQL/MariaDB dump reader: yields (table, {column: value}) from INSERT statements.

No MariaDB server needed. Handles quoted strings with backslash escapes, NULL and numbers.
"""
import re

_INSERT = re.compile(r"INSERT INTO `(\w+)` \(([^)]*)\) VALUES\s*", re.S)
_ESC = {"n": "\n", "r": "\r", "t": "\t", "0": "\0", "Z": "\x1a", "b": "\b"}


def _values(s, i):
    """Parse tuples starting at s[i]; return (list_of_tuples, end_index after ';')."""
    rows, n = [], len(s)
    while i < n:
        while s[i] in " \n\r\t,":
            i += 1
        if s[i] == ";":
            return rows, i + 1
        assert s[i] == "(", f"expected '(' at {i}: {s[i:i+40]!r}"
        i += 1
        row = []
        while True:
            while s[i] in " \n\r\t":
                i += 1
            c = s[i]
            if c == "'":
                i += 1
                buf = []
                while True:
                    c = s[i]
                    if c == "\\":
                        nx = s[i + 1]
                        buf.append(_ESC.get(nx, nx))
                        i += 2
                    elif c == "'":
                        if s[i + 1] == "'":
                            buf.append("'")
                            i += 2
                        else:
                            i += 1
                            break
                    else:
                        buf.append(c)
                        i += 1
                row.append("".join(buf))
            else:
                j = i
                while s[j] not in ",)":
                    j += 1
                tok = s[i:j].strip()
                i = j
                if tok.upper() == "NULL":
                    row.append(None)
                else:
                    try:
                        row.append(int(tok))
                    except ValueError:
                        try:
                            row.append(float(tok))
                        except ValueError:
                            row.append(tok)
            while s[i] in " \n\r\t":
                i += 1
            if s[i] == ",":
                i += 1
                continue
            if s[i] == ")":
                i += 1
                rows.append(row)
                break
    return rows, i


def read_dump(path):
    s = open(path, encoding="utf-8").read()
    pos = 0
    while True:
        m = _INSERT.search(s, pos)
        if not m:
            return
        table = m.group(1)
        cols = [c.strip().strip("`") for c in m.group(2).split(",")]
        rows, pos = _values(s, m.end())
        for r in rows:
            yield table, dict(zip(cols, r))
