"""Works out every formula in double-exposure.xlsx without Excel and compares it with the stored value.
Then changes the two limits and looks whether the result follows. Run: python code/check_workbook.py"""
import re
import sys
from fnmatch import fnmatchcase
from pathlib import Path

import openpyxl

FILE = Path(__file__).resolve().parent.parent / "double-exposure.xlsx"
sys.setrecursionlimit(10000)


class Vec(list):
    def _do(self, other, f):
        return Vec(f(a, b) for a, b in zip(self, other)) if isinstance(other, list) else Vec(f(a, other) for a in self)
    def __gt__(self, o): return self._do(o, lambda a, b: int(a > b))
    def __mul__(self, o): return self._do(o, lambda a, b: a * b)
    __rmul__ = __mul__
    def __add__(self, o): return self._do(o, lambda a, b: a + b)


def matches(v, c): return fnmatchcase(str(v), c) if isinstance(c, str) and "*" in c else v == c
def sumproduct(*v): return sum(v[0]) if len(v) == 1 else sum(a * b for a, b in zip(*v))
def countifs(*a): return sum(all(matches(a[i][n], a[i + 1]) for i in range(0, len(a), 2)) for n in range(len(a[0])))
def sumif(r, c, s): return sum(x for v, x in zip(r, s) if matches(v, c))
def sumifs(s, *a): return sum(x for n, x in enumerate(s) if all(matches(a[i][n], a[i + 1]) for i in range(0, len(a), 2)))
def text(v, f): return f"{v:.1%}" if f == "0.0%" else f"{v:.0f}"


class Book:
    def __init__(self, changes=()):
        self.sheets = {s.title: {c.coordinate: c.value for row in s.iter_rows() for c in row if c.value is not None} for s in openpyxl.load_workbook(FILE).worksheets}
        for (s, c), v in dict(changes).items():
            self.sheets[s][c] = v
        self.done = {}

    def value(self, sheet, ref):
        key = (sheet, ref)
        if key not in self.done:
            v = self.sheets[sheet].get(ref, 0)
            self.done[key] = self.work_out(sheet, v[1:]) if isinstance(v, str) and v.startswith("=") else v
        return self.done[key]

    def work_out(self, sheet, f):
        strings = []
        def keep(m): strings.append(m.group(1)); return f"\x00{len(strings) - 1}\x00"
        f = re.sub(r'"([^"]*)"', keep, f)
        parts = f.split("&")
        def one(p):
            def ref(m):
                s, c1, r1, c2, r2 = m.group(1) or sheet, m.group(2), m.group(3), m.group(4), m.group(5)
                return f"RANGE('{s}','{c1}',{r1},{r2})" if c2 else f"CELL('{s}','{c1}{r1}')"
            p = re.sub(r"(?:([A-Z][a-z]+)!)?\$?([A-Z]{1,2})\$?(\d+)(?::\$?([A-Z]{1,2})\$?(\d+))?(?![\w(])", ref, p)
            p = re.sub(r"(?<![<>=])=(?!=)", "==", p)
            p = re.sub(r"\x00(\d+)\x00", lambda m: repr(strings[int(m.group(1))]), p)
            return eval(p, {"RANGE": lambda s, c, a, b: Vec(self.value(s, f"{c}{i}") for i in range(a, b + 1)), "CELL": self.value,
                            "SUMPRODUCT": sumproduct, "SUM": lambda *v: sum(sum(x) if isinstance(x, list) else x for x in v), "COUNTIF": countifs, "COUNTIFS": countifs,
                            "SUMIF": sumif, "SUMIFS": sumifs, "IF": lambda c, a, b: a if c else b, "TEXT": text, "__builtins__": {}})
        v = [one(p) for p in parts]
        return v[0] if len(v) == 1 else "".join(str(x) for x in v)


def main():
    stored = openpyxl.load_workbook(FILE, data_only=True)
    book, n, bad = Book(), 0, []
    for s, cells in book.sheets.items():
        for ref, v in cells.items():
            if isinstance(v, str) and v.startswith("="):
                n += 1
                a, b = book.value(s, ref), stored[s][ref].value
                if (isinstance(b, str) and a != b) or (not isinstance(b, str) and abs(a - b) > 1e-6 * max(1, abs(b))):
                    bad.append((s, ref, v[:80], a, b))
    print(f"{n} formulas worked out, {len(bad)} differ from the stored value", bad[:5])
    for name, e, h in (("limits 25% higher", 1.25, 1.25), ("limits 25% lower", 0.75, 0.75)):
        b = Book({("Result", "C6"): e, ("Result", "C7"): h})
        print(f"{name}: {b.value('Result', 'C16')} regions face both, share {b.value('Result', 'C24'):.1%}; row in the table of tests: {b.value('Result', 'G39' if e > 1 else 'G40')} regions, {b.value('Result', 'I39' if e > 1 else 'I40'):.1%}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
