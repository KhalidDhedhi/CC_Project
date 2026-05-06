from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path
from tkinter import TclError
import sys

from nostalgic_calc.errors import NCalcError
from nostalgic_calc.lexer import Lexer
from nostalgic_calc.parser import Parser
from nostalgic_calc.pipeline import collect_input_names, compile_source, format_ast, format_ir, format_outputs, format_tokens
from nostalgic_calc.gui import launch_gui


def _read_interactive_source() -> str:
    print("NostalgicCalc interactive mode. Submit an empty line to run.")
    lines: list[str] = []
    while True:
        try:
            line = input("nc> ")
        except EOFError:
            break
        if line.strip() == "":
            break
        lines.append(line)
    return "\n".join(lines) + ("\n" if lines else "")


def _prompt_for_inputs(source: str) -> list[float]:
    program = Parser(Lexer().scan(source)).parse()
    names = collect_input_names(program)
    values: list[float] = []
    for name in names:
        raw = input(f"Enter value for {name}: ")
        values.append(float(raw))
    return values


def main() -> None:
    parser = ArgumentParser(description="NostalgicCalc compiler")
    parser.add_argument("input", nargs="?", help="Path to a .nc source file")
    parser.add_argument("--debug", action="store_true", help="Print tokens, AST, IR, optimized IR, and output")
    parser.add_argument("--interactive", action="store_true", help="Run in interactive mode")
    parser.add_argument("--gui", action="store_true", help="Open the graphical debug viewer")
    args = parser.parse_args()

    try:
        if args.gui:
            launch_gui()
            return

        if args.interactive:
            source = _read_interactive_source()
            if not source.strip():
                return
            inputs = _prompt_for_inputs(source)
            result = compile_source(source, inputs=inputs)
            if args.debug:
                print("=== TOKENS ===")
                print(format_tokens(result.tokens))
                print("=== AST ===")
                print(format_ast(result.ast))
                print("=== IR ===")
                print(format_ir(result.ir))
                print("=== OPTIMIZED IR ===")
                print(format_ir(result.optimized_ir))
            print("=== OUTPUT ===")
            print(format_outputs(result.outputs))
            return

        if not args.input:
            parser.print_help()
            return

        source = Path(args.input).read_text(encoding="utf-8")
        inputs = _prompt_for_inputs(source)
        result = compile_source(source, inputs=inputs)

        if args.debug:
            print("=== TOKENS ===")
            print(format_tokens(result.tokens))
            print("=== AST ===")
            print(format_ast(result.ast))
            print("=== IR ===")
            print(format_ir(result.ir))
            print("=== OPTIMIZED IR ===")
            print(format_ir(result.optimized_ir))
            print("=== OUTPUT ===")
            print(format_outputs(result.outputs))
        else:
            print(format_outputs(result.outputs))

    except NCalcError as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(1)
    except FileNotFoundError:
        print(f"Source file not found: {args.input}", file=sys.stderr)
        raise SystemExit(1)
    except TclError as exc:
        print(f"GUI error: {exc}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
