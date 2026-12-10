"""Мини mutation testing — Windows дээр mutmut 3 ажиллахгүй байсан тул орлуулга.

calc.py-д AST түвшинд нэг нэг өөрчлөлт (мутант) хийж, өгсөн тестийн хавтсыг
`pytest -x -q` ажиллуулна: тест унавал KILLED, бүгд давбал SURVIVED.

Операторууд:
  ROR  : <  <=  >  >=  хоорондын зааг солилт (<→<=, <=→<, >→>=, >=→>)
  CRP  : тоон тогтмол c → c+1 ба c-1 (bool биш)
  LCR  : and ↔ or
  AOR  : + → -, / → *
  SRV  : нэг үсэгт "A".."F" буцаах утга → "Z"

Ашиглах:  python tools/mini_mutation.py tests_ai1 [--deselect NODEID ...]
"""
import argparse
import ast
import copy
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = (ROOT / "calc.py").read_text(encoding="utf-8")

ROR = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt}


def mutation_sites(tree):
    """(тайлбар, мутацийг хэрэгжүүлэх функц) жагсаалт — тайлбар нь мөрийн дугаартай."""
    sites = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            for i, op in enumerate(node.ops):
                if type(op) in ROR:
                    new = ROR[type(op)]
                    sites.append((node, f"L{node.lineno} ROR {type(op).__name__}->{new.__name__}",
                                  lambda n, i=i, new=new: n.ops.__setitem__(i, new())))
        elif isinstance(node, ast.Constant) and type(node.value) in (int, float):
            for d in (1, -1):
                sites.append((node, f"L{node.lineno} CRP {node.value!r}->{node.value + d!r}",
                              lambda n, d=d: setattr(n, "value", n.value + d)))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in "ABCDF" \
                and len(node.value) == 1:
            sites.append((node, f"L{node.lineno} SRV {node.value!r}->'Z'",
                          lambda n: setattr(n, "value", "Z")))
        elif isinstance(node, ast.BoolOp):
            new = ast.Or if isinstance(node.op, ast.And) else ast.And
            sites.append((node, f"L{node.lineno} LCR {type(node.op).__name__}->{new.__name__}",
                          lambda n, new=new: setattr(n, "op", new())))
        elif isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Div)):
            new = ast.Sub if isinstance(node.op, ast.Add) else ast.Mult
            sites.append((node, f"L{node.lineno} AOR {type(node.op).__name__}->{new.__name__}",
                          lambda n, new=new: setattr(n, "op", new())))
    return sites


def mutants():
    base = ast.parse(SRC)
    n = len(mutation_sites(base))
    for k in range(n):
        tree = ast.parse(SRC)
        node, desc, apply = mutation_sites(tree)[k]
        apply(node)
        yield desc, ast.unparse(ast.fix_missing_locations(tree))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tests_dir")
    ap.add_argument("--deselect", nargs="*", default=[])
    args = ap.parse_args()

    killed, survived = 0, []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        shutil.copytree(ROOT / args.tests_dir, tmp / args.tests_dir,
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(ROOT / "pytest.ini", tmp / "pytest.ini")
        cmd = [sys.executable, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", args.tests_dir]
        for d in args.deselect:
            cmd += ["--deselect", d]
        for desc, code in mutants():
            (tmp / "calc.py").write_text(code, encoding="utf-8")
            r = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True)
            if r.returncode == 0:
                survived.append(desc)
            else:
                killed += 1
    total = killed + len(survived)
    print(f"suite={args.tests_dir} mutants={total} killed={killed} survived={len(survived)} "
          f"score={100 * killed / total:.1f}%")
    for s in survived:
        print("  SURVIVED", s)


if __name__ == "__main__":
    main()
