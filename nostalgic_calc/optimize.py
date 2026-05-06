from __future__ import annotations

import math

from .ir import IRBundle, Quad


class Optimizer:
    def optimize(self, bundle: IRBundle) -> IRBundle:
        folded = self._constant_fold(bundle)
        cleaned = self._eliminate_dead_temps(folded)
        return IRBundle(cleaned)

    def _constant_fold(self, bundle: IRBundle) -> list[Quad]:
        consts: dict[str, float] = {}
        out: list[Quad] = []

        for q in bundle.quads:
            if q.op == "CONST" and q.out is not None:
                consts[q.out] = float(q.arg1) if q.arg1 is not None else 0.0
                out.append(q)
                continue

            if q.op == "LOAD" and q.arg1 is not None and q.out is not None:
                if q.arg1 in consts:
                    val = consts[q.arg1]
                    consts[q.out] = val
                    out.append(Quad("CONST", str(val), None, q.out))
                else:
                    consts.pop(q.out, None)
                    out.append(q)
                continue

            if q.op in {"UPLUS", "UNEG", "ADD", "SUB", "MUL", "DIV", "POW", "SQRT"} and q.out is not None:
                v = self._try_eval(q, consts)
                if v is not None:
                    consts[q.out] = v
                    out.append(Quad("CONST", str(v), None, q.out))
                else:
                    consts.pop(q.out, None)
                    out.append(q)
                continue

            if q.op == "MOV" and q.arg1 is not None and q.out is not None:
                if q.arg1 in consts:
                    consts[q.out] = consts[q.arg1]
                    out.append(Quad("CONST", str(consts[q.arg1]), None, q.out))
                else:
                    consts.pop(q.out, None)
                    out.append(q)
                continue

            if q.op == "READ":
                if q.arg1 is not None:
                    consts.pop(q.arg1, None)
                out.append(q)
                continue

            out.append(q)

        return out

    def _try_eval(self, q: Quad, consts: dict[str, float]) -> float | None:
        def resolve(name: str | None) -> float | None:
            if name is None:
                return None
            if name in consts:
                return consts[name]
            try:
                return float(name)
            except ValueError:
                return None

        a1 = resolve(q.arg1)
        a2 = resolve(q.arg2)

        if q.op == "UPLUS":
            return a1
        if q.op == "UNEG":
            return -a1 if a1 is not None else None
        if q.op == "SQRT":
            if a1 is None or a1 < 0:
                return None
            return math.sqrt(a1)
        if a1 is None or (q.op not in {"UPLUS", "UNEG", "SQRT"} and a2 is None):
            return None
        if q.op == "ADD":
            return a1 + a2
        if q.op == "SUB":
            return a1 - a2
        if q.op == "MUL":
            return a1 * a2
        if q.op == "DIV":
            return None if a2 == 0 else a1 / a2
        if q.op == "POW":
            return a1 ** a2
        return None

    def _eliminate_dead_temps(self, quads: list[Quad]) -> list[Quad]:
        live: set[str] = set()
        kept: list[Quad] = []

        for q in reversed(quads):
            used = {n for n in [q.arg1, q.arg2] if n is not None}

            if q.op == "READ":
                kept.append(q)
                continue

            if q.op == "WRITE":
                if q.arg1 is not None:
                    live.add(q.arg1)
                kept.append(q)
                continue

            if q.out is not None:
                if q.out not in live:
                    continue
                live.remove(q.out)
                live.update(used)
                kept.append(q)
                continue

            live.update(used)
            kept.append(q)

        kept.reverse()
        return kept
