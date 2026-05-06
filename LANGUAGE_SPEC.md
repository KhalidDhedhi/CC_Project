# NostalgicCalc Language Specification (Project 2)

## 1. Program Model
A program is a sequence of line-oriented statements.
Semicolon is optional; newline is the primary statement separator.

## 2. Keywords
- `INPUT`
- `PRINT`

Keywords are case-insensitive in source, but canonical uppercase is recommended.

## 3. Identifiers
- Pattern: `[A-Za-z_][A-Za-z0-9_]*`
- Examples: `A`, `sum1`, `_temp`

## 4. Literals
- Number: integer or decimal
- Examples: `7`, `42`, `3.14`

## 5. Operators and Symbols
- Assignment: `=`
- Arithmetic: `+ - * / ^`
- Percentage postfix: `%`
- Grouping: `(` `)`

## 6. Statements
1. Input statement
   - `INPUT <identifier>`
2. Assignment statement
   - `<identifier> = <expression>`
3. Print statement
   - `PRINT <expression>`

## 7. Expressions
- Supports precedence and associativity:
  1. Parentheses and function calls
  2. Unary +, -
  3. Postfix %
  4. Exponent ^ (right-associative)
  5. Multiplication and division
  6. Addition and subtraction

## 8. Built-in Function
- `sqrt(<expression>)`

## 9. Grammar (EBNF)
```ebnf
program       ::= statement* EOF
statement     ::= input_stmt | assign_stmt | print_stmt
input_stmt    ::= "INPUT" IDENT
assign_stmt   ::= IDENT "=" expression
print_stmt    ::= "PRINT" expression

expression    ::= additive
additive      ::= multiplicative (("+" | "-") multiplicative)*
multiplicative::= power (("*" | "/") power)*
power         ::= unary ("^" power)?
unary         ::= ("+" | "-") unary | postfix
postfix       ::= primary ("%")*
primary       ::= NUMBER
               | IDENT
               | "sqrt" "(" expression ")"
               | "(" expression ")"
```

## 10. Valid Programs
```txt
INPUT A
INPUT B
SUM = A + B
PRINT SUM
```

```txt
RATE = 12%
PRICE = 500
FINAL = PRICE * (1 + RATE)
PRINT FINAL
```

```txt
X = 16
R = sqrt(X)
OUT = (R + 2) ^ 3
PRINT OUT
```

## 11. Invalid Programs
```txt
INPUT
PRINT A
```
Reason: missing identifier after INPUT.

```txt
X = sqrt(9
PRINT X
```
Reason: missing closing parenthesis.

## 12. Semantic Rules
- Variable must be defined before use, except in `INPUT` and left side of assignment.
- `sqrt` argument must be non-negative at execution time.
- Division by zero is an error.
