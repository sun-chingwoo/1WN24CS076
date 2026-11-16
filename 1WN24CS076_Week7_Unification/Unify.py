from dataclasses import dataclass
from typing import Tuple, Dict, Optional, Union


# ---------- Term representation ----------
@dataclass(frozen=True)
class Var:
    name: str
    def __repr__(self): return f"?{self.name}"

@dataclass(frozen=True)
class Const:
    name: str
    def __repr__(self): return self.name

@dataclass(frozen=True)
class Fn:                      # function symbol or predicate: f(t1, ..., tn)
    name: str
    args: Tuple["Term", ...]
    def __repr__(self): return f"{self.name}({', '.join(map(repr, self.args))})"

Term = Union[Var, Const, Fn]
Subst = Dict[Var, Term]


# ---------- Helpers ----------
def apply(t: Term, s: Subst) -> Term:
    """Apply substitution s to term t (follows chains of bindings)."""
    if isinstance(t, Var):
        return apply(s[t], s) if t in s else t
    if isinstance(t, Fn):
        return Fn(t.name, tuple(apply(a, s) for a in t.args))
    return t

def occurs(v: Var, t: Term, s: Subst) -> bool:
    """Occurs check: does v appear in t under s?"""
    t = apply(t, s)
    if isinstance(t, Var):
        return v == t
    if isinstance(t, Fn):
        return any(occurs(v, a, s) for a in t.args)
    return False


# ---------- Unification ----------
def unify(x: Term, y: Term, s: Optional[Subst] = None) -> Optional[Subst]:
    """Return the most general unifier (MGU) of x and y, or None if they don't unify."""
    if s is None:
        s = {}
    x, y = apply(x, s), apply(y, s)

    if x == y:
        return s
    if isinstance(x, Var):
        return bind(x, y, s)
    if isinstance(y, Var):
        return bind(y, x, s)
    if isinstance(x, Fn) and isinstance(y, Fn):
        if x.name != y.name or len(x.args) != len(y.args):
            return None
        for a, b in zip(x.args, y.args):
            s = unify(a, b, s)
            if s is None:
                return None
        return s
    return None  # distinct constants, or constant vs. function

def bind(v: Var, t: Term, s: Subst) -> Optional[Subst]:
    if occurs(v, t, s):
        return None  # occurs check failure, e.g. x = f(x)
    s = dict(s)
    s[v] = t
    return s


# ---------- Optional: tiny parser ----------
# Variables: lowercase-start identifiers; constants: Uppercase-start; functions: name(args)
def parse(text: str) -> Term:
    text = text.replace(" ", "")
    pos = 0

    def term():
        nonlocal pos
        start = pos
        while pos < len(text) and text[pos] not in "(),":
            pos += 1
        name = text[start:pos]
        if pos < len(text) and text[pos] == "(":
            pos += 1
            args = [term()]
            while text[pos] == ",":
                pos += 1
                args.append(term())
            pos += 1  # ')'
            return Fn(name, tuple(args))
        return Const(name) if name[0].isupper() else Var(name)

    return term()

def show(s: Optional[Subst]) -> str:
    if s is None:
        return "FAIL"
    # fully resolve bindings for display
    return "{" + ", ".join(f"{v} -> {apply(t, s)}" for v, t in s.items()) + "}"


# ---------- Tests ----------
if __name__ == "__main__":
    tests = [
        ("P(x, B)",            "P(A, y)"),             # x=A, y=B
        ("P(f(x), y)",         "P(f(A), g(z))"),       # x=A, y=g(z)
        ("Knows(John, x)",     "Knows(y, Mother(y))"), # y=John, x=Mother(John)
        ("P(x, x)",            "P(A, B)"),             # fail: A != B
        ("P(x)",               "P(f(x))"),             # fail: occurs check
        ("Q(x, f(y))",         "Q(f(z), x)"),          # x=f(z), y=z
    ]
    for a, b in tests:
        print(f"unify({a}, {b}) = {show(unify(parse(a), parse(b)))}")