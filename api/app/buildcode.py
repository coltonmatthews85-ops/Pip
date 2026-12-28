"""Pip builds by writing code. A tiny Python subset, interpreted here, never exec'd.

Allowed: variables, numbers, + - * / % //, comparisons, if, for ... in range(), and
box(x,y,z,width,height,depth,color)  cylinder/cone(x,y,z,radius,height,color)
sphere(x,y,z,radius,color)  sign(x,y,z,width,height,svg)
Options on any shape: turn=, anim="spin|bob|sway|pulse", speed=, axis="x|y|z"
"""
import ast
import math
import operator
import re

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
       ast.Mod: operator.mod, ast.FloorDiv: operator.floordiv, ast.Eq: operator.eq, ast.NotEq: operator.ne,
       ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge}

SHAPES = {"box": 7, "cylinder": 6, "cone": 6, "sphere": 5, "sign": 6}

def run(code: str) -> list[dict]:
    if len(code) > 8000:
        raise ValueError("Code is too long.")
    pieces, names, steps = [], {}, [0]

    def number(v):
        if not isinstance(v, (int, float)) or not math.isfinite(v) or abs(v) > 10000:
            raise ValueError("Numbers must be between -10000 and 10000.")
        return v

    def value(n):
        steps[0] += 1
        if steps[0] > 20000:
            raise ValueError("The code runs too long.")
        if isinstance(n, ast.Constant):
            return n.value if isinstance(n.value, str) else number(n.value)
        if isinstance(n, ast.Name) and n.id in names:
            return names[n.id]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -number(value(n.operand))
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return number(OPS[type(n.op)](number(value(n.left)), number(value(n.right))))
        if isinstance(n, ast.Compare) and len(n.ops) == 1 and type(n.ops[0]) in OPS:
            return OPS[type(n.ops[0])](value(n.left), value(n.comparators[0]))
        raise ValueError(f"Line {n.lineno}: that is not supported yet.")

    def shape(call):
        kind = call.func.id
        args = [value(a) for a in call.args]
        opts = {k.arg: value(k.value) for k in call.keywords}
        if len(args) != SHAPES[kind] or set(opts) - {"turn", "anim", "speed", "axis"}:
            raise ValueError(f"Line {call.lineno}: wrong arguments for {kind}.")
        x, y, z = (number(a) for a in args[:3])
        clamp = lambda v, lo=.05, hi=20: max(lo, min(hi, number(v)))
        extra = {}
        if kind == "box":
            w, h, d = (clamp(a) for a in args[3:6])
        elif kind in ("cylinder", "cone"):
            w = d = clamp(args[3]) * 2
            h = clamp(args[4])
        elif kind == "sphere":
            w = h = d = clamp(args[3]) * 2
        else:  # sign
            w, h, d = clamp(args[3]), clamp(args[4]), .05
            svg = str(args[5])
            if not svg.startswith("<svg") or len(svg) > 3000:
                raise ValueError(f"Line {call.lineno}: a sign needs SVG text under 3000 characters.")
            extra["svg"] = svg
        color = "#ffffff" if kind == "sign" else str(args[-1])
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise ValueError(f"Line {call.lineno}: colors look like '#aabbcc'.")
        anim, axis = opts.get("anim", ""), opts.get("axis", "y")
        if anim not in ("", "spin", "bob", "sway", "pulse") or axis not in ("x", "y", "z"):
            raise ValueError(f"Line {call.lineno}: anim is spin, bob, sway or pulse; axis is x, y or z.")
        if len(pieces) >= 300:
            raise ValueError("A build can have at most 300 shapes.")
        pieces.append({"shape": kind, "x": clamp(x, -24, 24), "y": clamp(y, 0, 30), "z": clamp(z, -24, 24),
                       "w": w, "h": h, "d": d, "color": color, "turn": number(opts.get("turn", 0)) % 360,
                       "anim": anim, "axis": axis, "speed": clamp(opts.get("speed", 1), -5, 5), **extra})

    def block(body):
        for n in body:
            steps[0] += 1
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
                names[n.targets[0].id] = value(n.value)
            elif isinstance(n, ast.If):
                block(n.body if value(n.test) else n.orelse)
            elif (isinstance(n, ast.For) and isinstance(n.target, ast.Name) and isinstance(n.iter, ast.Call)
                  and getattr(n.iter.func, "id", "") == "range" and not n.orelse):
                for i in range(*(int(value(a)) for a in n.iter.args)):
                    steps[0] += 1
                    if steps[0] > 20000:
                        raise ValueError("The code runs too long.")
                    names[n.target.id] = i
                    block(n.body)
            elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and getattr(n.value.func, "id", "") in SHAPES:
                shape(n.value)
            else:
                raise ValueError(f"Line {n.lineno}: that is not supported yet.")

    try:
        block(ast.parse(code).body)
    except (SyntaxError, ZeroDivisionError, TypeError, RecursionError) as exc:
        raise ValueError(f"{type(exc).__name__}: {exc}")
    if not pieces:
        raise ValueError("The code built nothing.")
    return pieces
