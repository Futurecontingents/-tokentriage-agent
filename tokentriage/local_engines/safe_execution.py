from __future__ import annotations

import ast
import operator
from dataclasses import dataclass

_BINARY = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}


@dataclass(frozen=True, slots=True)
class ExecutionResult:
    accepted: bool
    output: str
    reason: str


def execute_bounded_python(source: str) -> ExecutionResult:
    """Interpret a deliberately tiny expression/assignment/print subset."""
    if len(source) > 2_000:
        return ExecutionResult(False, "", "source_too_large")
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return ExecutionResult(False, "", "syntax_error")
    if sum(1 for _ in ast.walk(tree)) > 100:
        return ExecutionResult(False, "", "ast_too_large")
    forbidden = (
        ast.Import,
        ast.ImportFrom,
        ast.Attribute,
        ast.Subscript,
        ast.Lambda,
        ast.FunctionDef,
        ast.AsyncFunctionDef,
        ast.ClassDef,
        ast.For,
        ast.While,
        ast.With,
        ast.Try,
        ast.Raise,
        ast.Delete,
        ast.Global,
        ast.Nonlocal,
        ast.Await,
        ast.Yield,
        ast.YieldFrom,
    )
    if any(isinstance(node, forbidden) for node in ast.walk(tree)):
        return ExecutionResult(False, "", "forbidden_ast_node")

    environment: dict[str, int | float | str | bool] = {}
    outputs: list[str] = []
    try:
        for statement in tree.body:
            if isinstance(statement, ast.Assign) and len(statement.targets) == 1:
                target = statement.targets[0]
                if not isinstance(target, ast.Name) or target.id.startswith("_"):
                    raise ValueError("unsafe_assignment")
                environment[target.id] = _evaluate(statement.value, environment)
            elif isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Call):
                call = statement.value
                if not isinstance(call.func, ast.Name) or call.func.id != "print" or call.keywords:
                    raise ValueError("unsupported_call")
                values = [_evaluate(argument, environment) for argument in call.args]
                outputs.append(" ".join(str(value) for value in values))
            else:
                raise ValueError("unsupported_statement")
    except (ArithmeticError, KeyError, TypeError, ValueError) as exc:
        return ExecutionResult(False, "", str(exc))
    if not outputs:
        return ExecutionResult(False, "", "no_print_output")
    return ExecutionResult(True, "\n".join(outputs), "bounded_ast_execution")


def _evaluate(node: ast.AST, environment: dict[str, int | float | str | bool]) -> int | float | str | bool:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float, str, bool)):
        return node.value
    if isinstance(node, ast.Name) and node.id in environment:
        return environment[node.id]
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY:
        left = _evaluate(node.left, environment)
        right = _evaluate(node.right, environment)
        result = _BINARY[type(node.op)](left, right)
        if isinstance(result, (int, float)) and abs(result) > 10**18:
            raise ValueError("numeric_bound_exceeded")
        return result
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
        return _UNARY[type(node.op)](_evaluate(node.operand, environment))
    raise ValueError("unsupported_expression")
