from __future__ import annotations

import math

from .ir import IRBundle, Quad


class ExecutionError(Exception):
    pass


class Interpreter:
    def __init__(self) -> None:
        self.env: dict[str, float] = {}

    def run(self, bundle: IRBundle, inputs: list[float] | None = None) -> list[float]:
        provided = list(inputs or [])
        outputs: list[float] = []

        for q in bundle.quads:
            if q.op == "CONST":
                if q.out is not None:
                    self.env[q.out] = float(q.arg1 or 0)
                continue

            if q.op == "LOAD":
                if q.arg1 is None or q.out is None:
                    continue
                self.env[q.out] = self._resolve(q.arg1)
                continue

            if q.op == "READ":
                if q.arg1 is None:
                    continue
                if not provided:
                    raise ExecutionError(f"Missing input for {q.arg1}")
                self.env[q.arg1] = float(provided.pop(0))
                continue

            if q.op == "MOV":
                if q.arg1 is None or q.out is None:
                    continue
                self.env[q.out] = self._resolve(q.arg1)
                continue

            if q.op in {"UPLUS", "UNEG", "ADD", "SUB", "MUL", "DIV", "POW", "SQRT"}:
                if q.out is None:
                    continue
                self.env[q.out] = self._eval_arith(q)
                continue

            if q.op == "WRITE":
                if q.arg1 is None:
                    continue
                outputs.append(self._resolve(q.arg1))
                continue

        return outputs

    def _resolve(self, name: str) -> float:
        try:
            return float(name)
        except ValueError:
            if name not in self.env:
                raise ExecutionError(f"Undefined value '{name}'")
            return self.env[name]

    def _eval_arith(self, q: Quad) -> float:
        a1 = self._resolve(q.arg1) if q.arg1 is not None else 0.0
        a2 = self._resolve(q.arg2) if q.arg2 is not None else 0.0

        if q.op == "UPLUS":
            return a1
        if q.op == "UNEG":
            return -a1
        if q.op == "ADD":
            return a1 + a2
        if q.op == "SUB":
            return a1 - a2
        if q.op == "MUL":
            return a1 * a2
        if q.op == "DIV":
            if a2 == 0:
                raise ExecutionError("Division by zero")
            return a1 / a2
        if q.op == "POW":
            return a1 ** a2
        if q.op == "SQRT":
            if a1 < 0:
                raise ExecutionError("sqrt() of negative value")
            return math.sqrt(a1)
        raise ExecutionError(f"Unsupported operation {q.op}")
