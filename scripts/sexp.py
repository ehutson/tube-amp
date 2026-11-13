"""Minimal S-expression reader/writer for KiCad files."""
import os
import re

TOK = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+')


def parse(text):
    stack, cur = [], []
    for m in TOK.finditer(text):
        t = m.group(0)
        if t == "(":
            stack.append(cur)
            cur = []
        elif t == ")":
            done = cur
            cur = stack.pop()
            cur.append(done)
        else:
            cur.append(t)
    return cur[0]


def dump(node, ind=0):
    if not isinstance(node, list):
        return node
    flat = "(" + " ".join(dump(n) for n in node) + ")"
    if len(flat) < 110 and "\n" not in flat:
        return flat
    pad = "\t" * (ind + 1)
    out = "(" + (node[0] if not isinstance(node[0], list) else "")
    rest = node[1:] if not isinstance(node[0], list) else node
    for n in rest:
        if isinstance(n, list):
            out += "\n" + pad + dump(n, ind + 1)
        else:
            out += " " + n
    return out + "\n" + "\t" * ind + ")"


def find(node, name):
    return [n for n in node if isinstance(n, list) and n and n[0] == name]


def lib_symbol(libfile, name):
    if not os.path.exists(libfile):      # KiCad 10: one file per symbol in <lib>.kicad_symdir/
        libfile = os.path.join(libfile + "dir", name + ".kicad_sym")
    root = parse(open(libfile).read())
    for n in find(root, "symbol"):
        if n[1] == f'"{name}"':
            return n
    raise KeyError(name)


def pins(sym):
    """-> {unit: [(number, name, x, y, angle)]}"""
    out = {}
    for sub in find(sym, "symbol"):
        m = re.match(r'"(.+)_(\d+)_(\d+)"', sub[1])
        unit = int(m.group(2))
        for p in find(sub, "pin"):
            at = find(p, "at")[0]
            num = find(p, "number")[0][1].strip('"')
            nm = find(p, "name")[0][1].strip('"')
            out.setdefault(unit, []).append((num, nm, float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0))
    return out
