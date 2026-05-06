from __future__ import annotations

import unittest

from nostalgic_calc.execute import ExecutionError, Interpreter
from nostalgic_calc.irgen import IRGenerator
from nostalgic_calc.lexer import Lexer
from nostalgic_calc.optimize import Optimizer
from nostalgic_calc.parser import Parser
from nostalgic_calc.semantic import SemanticAnalyzer


def compile_bundle(src: str):
    program = Parser(Lexer().scan(src)).parse()
    SemanticAnalyzer().analyze(program)
    ir = IRGenerator().generate(program)
    opt = Optimizer().optimize(ir)
    return ir, opt


class OptimizeExecuteTests(unittest.TestCase):
    def test_constant_folding_reduces_ops(self) -> None:
        src = "A = (2 + 3) * 4\nB = 99\nPRINT A\n"
        ir, opt = compile_bundle(src)
        self.assertGreater(len(ir.quads), len(opt.quads))
        ops = [q.op for q in opt.quads]
        self.assertNotIn("ADD", ops)
        self.assertNotIn("MUL", ops)

    def test_execution_returns_expected_output(self) -> None:
        src = "INPUT A\nINPUT B\nSUM = A + B\nPRINT SUM\n"
        _, opt = compile_bundle(src)
        out = Interpreter().run(opt, inputs=[7, 8])
        self.assertEqual(out, [15.0])

    def test_runtime_division_by_zero(self) -> None:
        src = "X = 10 / (2 - 2)\nPRINT X\n"
        _, opt = compile_bundle(src)
        with self.assertRaises(ExecutionError):
            Interpreter().run(opt)


if __name__ == "__main__":
    unittest.main()
