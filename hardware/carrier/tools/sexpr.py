# Lector/escritor minimo de expresiones S de KiCad.
#
# Una lista es una list de Python; un atomo sin comillas es str; un texto entre
# comillas es Q (subclase de str) para poder escribirlo igual que se leyo.

import re


class Q(str):
    """Texto entre comillas."""


_ESC = re.compile(r'\\(.)', re.S)
_DES = {"n": "\n", "t": "\t"}

_TOK = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))', re.S)


def parse(texto):
    pila, actual = [], []
    pos = 0
    while True:
        m = _TOK.match(texto, pos)
        if not m:
            break
        pos = m.end()
        abre, cierra, citado, atomo = m.groups()
        if abre:
            pila.append(actual)
            actual = []
        elif cierra:
            hecho = actual
            actual = pila.pop()
            actual.append(hecho)
        elif citado is not None:
            actual.append(Q(_ESC.sub(lambda m: _DES.get(m.group(1), m.group(1)), citado)))
        elif atomo is not None:
            actual.append(atomo)
    return actual[0] if len(actual) == 1 else actual


def dump(e, nivel=0):
    if isinstance(e, Q):
        return '"' + e.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'
    if not isinstance(e, list):
        if isinstance(e, float):
            t = ("%.4f" % e).rstrip("0").rstrip(".")
            return "0" if t in ("-0", "") else t
        return str(e)
    if not e:
        return "()"
    # Lista de atomos (o de listas de atomos cortas, como (xy ..)): una linea.
    if all(not isinstance(x, list) for x in e) or \
            (e[0] == "pts" and all(len(x) <= 3 for x in e[1:] if isinstance(x, list))):
        return "(" + " ".join(dump(x, nivel + 1) for x in e) + ")"
    sangria = "\t" * (nivel + 1)
    # Los atomos del principio en la primera linea; el resto, uno por linea,
    # en el mismo orden.
    k = 0
    while k < len(e) and not isinstance(e[k], list):
        k += 1
    partes = ["(" + " ".join(dump(x) for x in e[:k])]
    for x in e[k:]:
        partes.append("\n" + sangria + dump(x, nivel + 1))
    return "".join(partes) + "\n" + "\t" * nivel + ")"


def find(e, nombre):
    """Primer hijo (lista) con ese nombre."""
    for x in e:
        if isinstance(x, list) and x and x[0] == nombre:
            return x
    return None


def find_all(e, nombre):
    return [x for x in e if isinstance(x, list) and x and x[0] == nombre]


def walk(e, nombre):
    """Todas las listas con ese nombre, a cualquier profundidad."""
    if isinstance(e, list):
        if e and e[0] == nombre:
            yield e
        for x in e:
            yield from walk(x, nombre)
