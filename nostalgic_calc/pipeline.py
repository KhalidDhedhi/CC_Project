from __future__ import annotations

from dataclasses import dataclass
from pprint import pformat

from .execute import Interpreter
from .irgen import IRGenerator
from .lexer import Lexer
from .optimize import Optimizer
from .parser import Parser
from .semantic import SemanticAnalyzer
from .ast import (
    AssignStmt,
    BinaryExpr,
    FuncCallExpr,
    InputStmt,
    Num,
    PercentExpr,
    PrintStmt,
    Program,
    UnaryExpr,
    Var,
)
from .ir import IRBundle, Quad


@dataclass(frozen=True)
class CompilationResult:
    source: str
    tokens: list
    ast: Program
    ir: IRBundle
    optimized_ir: IRBundle
    outputs: list[float]


def collect_input_names(program: Program) -> list[str]:
    return [stmt.name for stmt in program.lines if isinstance(stmt, InputStmt)]


def compile_source(source: str, inputs: list[float] | None = None) -> CompilationResult:
    tokens = Lexer().scan(source)
    ast = Parser(tokens).parse()
    SemanticAnalyzer().analyze(ast)
    ir = IRGenerator().generate(ast)
    optimized_ir = Optimizer().optimize(ir)
    outputs = Interpreter().run(optimized_ir, inputs=inputs)
    return CompilationResult(source, tokens, ast, ir, optimized_ir, outputs)


def format_tokens(tokens: list) -> str:
    if not tokens:
        return "<no tokens>"
    return "\n".join(pformat(token) for token in tokens)


def format_ast(program: Program) -> str:
    label, children = _ast_node(program)
    lines = [label]
    for index, child in enumerate(children):
        _render_tree(child, lines, "", index == len(children) - 1)
    return "\n".join(lines)


def format_ir(bundle: IRBundle) -> str:
    if not bundle.quads:
        return "<no IR>"
    lines = ["Idx | Quad", "----+----------------------------------------------"]
    for i, quad in enumerate(bundle.quads, 1):
        lines.append(f"{i:>3} | {_quad_text(quad)}")
    return "\n".join(lines)


def format_outputs(outputs: list[float]) -> str:
    return "<no output>" if not outputs else "\n".join(str(v) for v in outputs)


def _render_tree(node: tuple[str, list], lines: list[str], prefix: str, is_last: bool) -> None:
    label, children = node
    connector = "\\- " if is_last else "+- "
    lines.append(f"{prefix}{connector}{label}")
    child_prefix = prefix + ("   " if is_last else "|  ")
    for index, child in enumerate(children):
        _render_tree(child, lines, child_prefix, index == len(children) - 1)


def _ast_node(value: object) -> tuple[str, list]:
    if isinstance(value, Program):
        return ("Program", [_ast_node(stmt) for stmt in value.lines])
    if isinstance(value, InputStmt):
        return (f"Input({value.name})", [])
    if isinstance(value, PrintStmt):
        return ("Print", [_ast_node(value.expr)])
    if isinstance(value, AssignStmt):
        return (f"Assign({value.name})", [_ast_node(value.expr)])
    if isinstance(value, Num):
        return (f"Num({value.value})", [])
    if isinstance(value, Var):
        return (f"Var({value.name})", [])
    if isinstance(value, UnaryExpr):
        return (f"Unary({value.op})", [_ast_node(value.value)])
    if isinstance(value, BinaryExpr):
        return (f"Binary({value.op})", [_ast_node(value.left), _ast_node(value.right)])
    if isinstance(value, PercentExpr):
        return ("Percent", [_ast_node(value.value)])
    if isinstance(value, FuncCallExpr):
        return (f"Call({value.name})", [_ast_node(value.arg)])
    return (value.__class__.__name__, [])


def _quad_text(quad: Quad) -> str:
    if quad.op == "READ":
        return f"READ {quad.arg1}"
    if quad.op == "WRITE":
        return f"WRITE {quad.arg1}"
    if quad.op == "CONST":
        return f"{quad.out} = CONST {quad.arg1}"
    if quad.op == "LOAD":
        return f"{quad.out} = LOAD {quad.arg1}"
    if quad.op == "MOV":
        return f"{quad.out} = {quad.arg1}"
    if quad.op in {"UPLUS", "UNEG", "SQRT"}:
        return f"{quad.out} = {quad.op} {quad.arg1}"
    if quad.op in {"ADD", "SUB", "MUL", "DIV", "POW"}:
        return f"{quad.out} = {quad.arg1} {quad.op} {quad.arg2}"
    return pformat(quad)
