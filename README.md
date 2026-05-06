# NostalgicCalc Compiler (Project 2)

NostalgicCalc is a separate compiler project for CS4031 Compiler Construction.
It is intentionally designed with a different language style and architecture from Project 1.

## Theme
Old-school programmable calculator language with line-based statements.

## Current Scope (v1)
- INPUT statements for runtime values
- Variable assignment
- Arithmetic expressions: +, -, *, /, ^
- sqrt(expr)
- Percentage operator `%` as postfix (e.g., `tax = 10%`)
- PRINT statements

## Planned Compiler Pipeline
1. Lexical analysis
2. Syntax analysis (AST)
3. Semantic analysis (symbol table)
4. Intermediate code generation (quad-style IR)
5. Optimization (constant folding + dead temp elimination)
6. Execution (IR interpreter)

## Directory Layout
- nostalgic_calc/: source package
- examples/: sample NostalgicCalc programs
- tests/: unit/integration tests
- LANGUAGE_SPEC.md: formal language rules

## Running
- `py run_ncalc.py examples/sample_01.nc`
- `py run_ncalc.py examples/sample_01.nc --debug`
- `py run_ncalc.py --interactive`
- `py run_ncalc.py --gui`

When a program uses `INPUT`, the CLI asks for values in the terminal and the GUI uses the `Input values` field.

The GUI opens a debug studio with tabs for Tokens, AST, IR, Optimized IR, Output, and Status.
