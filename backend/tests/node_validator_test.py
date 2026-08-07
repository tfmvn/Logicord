#!/usr/bin/env python3
"""
Logicord Node Validator
=======================

Validates every node implementation under ``backend/nodes/`` against the
engine architecture.  For each node directory the validator checks:

 1.  ``definition.json`` exists.
 2.  ``executor.py`` exists.
 3.  ``definition.json`` is valid JSON.
 4.  Required top-level fields exist: ``id``, ``version``, ``metadata``, ``ports``.
 5.  Every port ``id`` is unique within the definition.
 6.  Every property ``id`` is unique within the definition.
 7.  Every execution output port ``id`` is unique.
 8.  Every data output port ``id`` is unique.
 9.  ``executor.py`` parses with ``ast`` (no syntax errors).
10.  ``execute(context)`` is defined at module level.
11.  Every ``return`` inside ``execute()`` returns a dict literal.
12.  Every returned dict contains the keys ``execution`` and ``outputs``.
13.  The value of ``outputs`` is always a dict literal.
14.  Every ``execution`` string matches a declared execution output port.
15.  Every key inside ``outputs`` matches a declared data output port.
16.  Warn if the executor writes to ``context.data``.
17.  Warn if ``executor.py`` contains ``print()`` calls.
18.  Warn if ``executor.py`` contains ``TODO`` comments.
19.  Warn if ``execute()`` contains ``pass`` statements.
20.  Report duplicate node IDs across the entire project.

Run directly::

    python3 backend/tests/node_validator_test.py

Or via pytest::

    pytest backend/tests/node_validator_test.py
"""

from __future__ import annotations

import ast
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #

NODES_DIR = Path(__file__).resolve().parent.parent / "nodes"

# Display symbols
PASS_SYM = "✓"
WARN_SYM = "⚠"
FAIL_SYM = "❌"

# Required top-level keys in every definition.json
REQUIRED_DEF_FIELDS = ("id", "version", "metadata", "ports")


# --------------------------------------------------------------------------- #
# Result container
# --------------------------------------------------------------------------- #

class NodeReport:
    """Accumulates pass / warning / error messages for a single node."""

    def __init__(self, node_name: str, node_dir: Path) -> None:
        self.node_name = node_name
        self.node_dir = node_dir
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.passed: list[str] = []

    # -- mutators ----------------------------------------------------------
    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def ok(self, msg: str) -> None:
        self.passed.append(msg)

    # -- status ------------------------------------------------------------
    @property
    def status(self) -> str:
        if self.errors:
            return FAIL_SYM
        if self.warnings:
            return WARN_SYM
        return PASS_SYM


# --------------------------------------------------------------------------- #
# AST helpers
# --------------------------------------------------------------------------- #

def _is_context_data(node: ast.AST) -> bool:
    """Return *True* if *node* is or contains an attribute access to ``context.data``."""
    for sub in ast.walk(node):
        if (
            isinstance(sub, ast.Attribute)
            and sub.attr == "data"
            and isinstance(sub.value, ast.Name)
            and sub.value.id == "context"
        ):
            return True
    return False


def _find_execute_function(tree: ast.Module) -> ast.FunctionDef | None:
    """Return the module-level ``execute`` function, or ``None``."""
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "execute":
            return node
    return None


def _const_str(node: ast.AST) -> str | None:
    """If *node* is a string constant, return its value; otherwise ``None``."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _dict_literal_keys(ret_node: ast.Return) -> dict[str, ast.AST] | None:
    """
    Given a ``Return`` node, if it returns a literal dict, return a mapping
    of string-key → value-AST-node.  Return ``None`` when the return value
    is not a literal dict (e.g. a variable or function call).
    """
    if not isinstance(ret_node.value, ast.Dict):
        return None
    keys: dict[str, ast.AST] = {}
    for key_node, value_node in zip(ret_node.value.keys, ret_node.value.values):
        if isinstance(key_node, ast.Constant) and isinstance(key_node.value, str):
            keys[key_node.value] = value_node
    return keys


# --------------------------------------------------------------------------- #
# Node discovery
# --------------------------------------------------------------------------- #

def find_node_dirs(base_dir: Path) -> list[Path]:
    """Return sorted list of directories that contain a ``definition.json``."""
    return sorted(
        (p.parent for p in base_dir.rglob("definition.json")),
        key=lambda d: str(d),
    )


def find_orphan_executors(base_dir: Path) -> list[Path]:
    """Return directories containing ``executor.py`` but no ``definition.json``."""
    orphans: list[Path] = []
    for exec_file in sorted(base_dir.rglob("executor.py"), key=lambda p: str(p)):
        if not (exec_file.parent / "definition.json").exists():
            orphans.append(exec_file.parent)
    return orphans


# --------------------------------------------------------------------------- #
# Per-node validation
# --------------------------------------------------------------------------- #

def validate_node(node_dir: Path) -> NodeReport:
    """Run all checks on a single node directory and return a ``NodeReport``."""

    rel = node_dir.relative_to(NODES_DIR)
    node_name = "/".join(rel.parts)
    report = NodeReport(node_name, node_dir)

    def_json = node_dir / "definition.json"
    exec_py = node_dir / "executor.py"

    # --- Check 1: definition.json exists --------------------------------
    if not def_json.exists():
        report.error("definition.json is missing")
        return report
    report.ok("definition.json exists")

    # --- Check 2: executor.py exists ------------------------------------
    if not exec_py.exists():
        report.error("executor.py is missing")
        return report
    report.ok("executor.py exists")

    # --- Check 3: definition.json is valid JSON --------------------------
    try:
        raw_text = def_json.read_text(encoding="utf-8")
        definition: dict[str, Any] = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        report.error(f"definition.json contains invalid JSON: {exc}")
        return report
    report.ok("definition.json is valid JSON")

    # ``node_path`` is injected by the Registry, not part of the file
    definition.pop("node_path", None)

    # --- Check 4: required fields ----------------------------------------
    for field in REQUIRED_DEF_FIELDS:
        if field not in definition:
            report.error(f"definition.json missing required field: {field!r}")

    # ``metadata`` sub-fields (title + category are required per schema)
    metadata = definition.get("metadata", {})
    if isinstance(metadata, dict):
        if "title" not in metadata:
            report.error("metadata missing 'title'")
        if "category" not in metadata:
            report.error("metadata missing 'category'")
    report.ok("all required definition fields present")

    node_id = definition.get("id", "")
    ports = definition.get("ports", [])
    props = definition.get("properties", [])

    # --- Port / property uniqueness checks (5–8) -------------------------
    port_ids = [p.get("id", "") for p in ports if isinstance(p, dict)]

    dup_ports = [pid for pid, cnt in Counter(port_ids).items() if cnt > 1]
    if dup_ports:
        report.error(f"duplicate port IDs: {', '.join(sorted(set(dup_ports)))}")
    else:
        report.ok("port IDs are unique")

    prop_ids = [p.get("id", "") for p in props if isinstance(p, dict)]
    dup_props = [pid for pid, cnt in Counter(prop_ids).items() if cnt > 1]
    if dup_props:
        report.error(f"duplicate property IDs: {', '.join(sorted(set(dup_props)))}")
    else:
        report.ok("property IDs are unique")

    exec_output_ports = [
        p["id"] for p in ports
        if isinstance(p, dict)
        and p.get("direction") == "output"
        and p.get("kind") == "execution"
        and "id" in p
    ]
    dup_exec_out = [pid for pid, cnt in Counter(exec_output_ports).items() if cnt > 1]
    if dup_exec_out:
        report.error(
            f"duplicate execution output ports: {', '.join(sorted(set(dup_exec_out)))}"
        )
    else:
        report.ok("execution output ports are unique")

    data_output_ports = [
        p["id"] for p in ports
        if isinstance(p, dict)
        and p.get("direction") == "output"
        and p.get("kind") == "data"
        and "id" in p
    ]
    dup_data_out = [pid for pid, cnt in Counter(data_output_ports).items() if cnt > 1]
    if dup_data_out:
        report.error(
            f"duplicate data output ports: {', '.join(sorted(set(dup_data_out)))}"
        )
    else:
        report.ok("data output ports are unique")

    # --- Parse executor.py (check 9) ------------------------------------
    try:
        source = exec_py.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(exec_py))
    except SyntaxError as exc:
        report.error(f"executor.py has a syntax error: {exc}")
        return report
    report.ok("executor.py parses without syntax errors")

    # --- Check 10: execute(context) function exists ----------------------
    exec_func = _find_execute_function(tree)
    if exec_func is None:
        report.error("execute(context) function not found at module level")
        return report
    report.ok("execute(context) function defined")

    if exec_func.args.args:
        first_param = exec_func.args.args[0].arg
        if first_param != "context":
            report.error(
                f"execute() first parameter is '{first_param}', expected 'context'"
            )
        else:
            report.ok("execute(context) signature correct")
    else:
        report.error("execute() has no parameters")

    # --- Collect return statements inside execute() ----------------------
    return_nodes = [
        n for n in ast.walk(exec_func)
        if isinstance(n, ast.Return)
    ]

    if not return_nodes:
        report.error("execute() has no return statements")
    else:
        report.ok(f"execute() has {len(return_nodes)} return statement(s)")

    # --- Check 11: every return is a dict literal ------------------------
    for i, ret in enumerate(return_nodes, 1):
        if ret.value is None:
            report.error(f"return #{i} is a bare return (no value)")
        elif not isinstance(ret.value, ast.Dict):
            report.error(
                f"return #{i} does not return a dict literal "
                f"(returns {type(ret.value).__name__})"
            )

    # --- Checks 12–15: dict structure & port matching --------------------
    for i, ret in enumerate(return_nodes, 1):
        if not isinstance(ret.value, ast.Dict):
            continue

        keys_map = _dict_literal_keys(ret)
        if keys_map is None:
            report.warn(f"return #{i}: could not statically analyse dict keys")
            continue

        # Check 12: required keys
        for required_key in ("execution", "outputs"):
            if required_key not in keys_map:
                report.error(f"return #{i}: missing required key '{required_key}'")

        # Check 13: outputs is a dict literal
        if "outputs" in keys_map:
            outputs_val = keys_map["outputs"]
            if not isinstance(outputs_val, ast.Dict):
                report.error(
                    f"return #{i}: 'outputs' is not a dict literal "
                    f"(type: {type(outputs_val).__name__})"
                )
            else:
                # Check 15: every output key matches a data output port
                for key_node in outputs_val.keys:
                    key_str = _const_str(key_node)
                    if key_str is None:
                        report.warn(
                            f"return #{i}: output key is not a string literal"
                        )
                        continue
                    if key_str not in data_output_ports:
                        available = ", ".join(data_output_ports) if data_output_ports else "none"
                        report.error(
                            f"return #{i}: output key '{key_str}' is not a "
                            f"declared data output port (available: {available})"
                        )

        # Check 14: execution value matches an execution output port
        if "execution" in keys_map:
            exec_val = keys_map["execution"]
            exec_str = _const_str(exec_val)
            if exec_str is None:
                report.warn(
                    f"return #{i}: 'execution' value is not a string literal"
                )
            elif exec_str not in exec_output_ports:
                available = ", ".join(exec_output_ports) if exec_output_ports else "none"
                report.error(
                    f"return #{i}: execution value '{exec_str}' is not a "
                    f"declared execution output port (available: {available})"
                )

    # --- Check 16: warn on writes to context.data -------------------------
    # Inspect every Assign / AugAssign in the entire module.
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if _is_context_data(target):
                    report.warn(
                        f"writes to context.data detected (line {node.lineno}); "
                        f"prefer returning data via outputs"
                    )
        elif isinstance(node, ast.AugAssign):
            if _is_context_data(node.target):
                report.warn(
                    f"writes to context.data detected (line {node.lineno})"
                )

    # --- Check 17: warn on print() calls ----------------------------------
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name) and func.id == "print":
                report.warn(f"print() call detected (line {node.lineno})")

    # --- Check 18: warn on TODO comments ----------------------------------
    for i, line in enumerate(source.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("#") and "TODO" in stripped.upper():
            report.warn(f"TODO comment detected (line {i})")

    # --- Check 19: warn on pass in execute() ------------------------------
    for node in ast.walk(exec_func):
        if isinstance(node, ast.Pass):
            report.warn(f"pass statement in execute() (line {node.lineno})")

    return report


# --------------------------------------------------------------------------- #
# Cross-node validation (check 20)
# --------------------------------------------------------------------------- #

def check_duplicate_ids(reports: list[NodeReport]) -> list[str]:
    """Return a list of error messages for duplicate node IDs across reports."""
    id_dir_pairs: list[tuple[str, str]] = []
    for rpt in reports:
        def_json = rpt.node_dir / "definition.json"
        if def_json.exists():
            try:
                data = json.loads(def_json.read_text(encoding="utf-8"))
                nid = data.get("id", "")
                if nid:
                    id_dir_pairs.append((nid, rpt.node_name))
            except json.JSONDecodeError:
                pass

    id_counts = Counter(nid for nid, _ in id_dir_pairs)
    dup_ids = {nid for nid, cnt in id_counts.items() if cnt > 1}
    errors: list[str] = []
    for nid in sorted(dup_ids):
        locations = [name for _nid, name in id_dir_pairs if _nid == nid]
        errors.append(
            f"duplicate node ID '{nid}' found in: {', '.join(locations)}"
        )
    return errors


# --------------------------------------------------------------------------- #
# Reporting
# --------------------------------------------------------------------------- #

def print_report(reports: list[NodeReport], duplicate_errors: list[str],
                 orphans: list[Path]) -> tuple[int, int, int, int]:
    """Print the validation report.  Returns (checked, passed, warned, errors)."""

    print()
    for rpt in reports:
        print(f"{rpt.status} {rpt.node_name}")

    # Detailed output for nodes with warnings or errors
    detail_shown = False
    for rpt in reports:
        if not rpt.errors and not rpt.warnings:
            continue
        detail_shown = True
        print(f"\n--- {rpt.node_name} ({rpt.status}) ---")
        if rpt.errors:
            print("  errors:")
            for e in rpt.errors:
                print(f"    - {e}")
        if rpt.warnings:
            print("  warnings:")
            for w in rpt.warnings:
                print(f"    - {w}")

    if orphans:
        print("\n--- orphan executors (executor.py without definition.json) ---")
        for od in orphans:
            rel = od.relative_to(NODES_DIR)
            print(f"  {rel}")

    if duplicate_errors:
        print("\n--- duplicate node IDs ---")
        for e in duplicate_errors:
            print(f"  - {e}")

    # Summary
    checked = len(reports) + len(orphans)
    passed = sum(1 for r in reports if not r.errors and not r.warnings)
    warned = sum(1 for r in reports if not r.errors and r.warnings)
    errors = sum(1 for r in reports if r.errors) + len(duplicate_errors) + len(orphans)

    print()
    print("─" * 60)
    print(f"Nodes checked: {checked}")
    print(f"Passed:        {passed}")
    print(f"Warnings:      {warned}")
    print(f"Errors:        {errors}")
    print()

    return checked, passed, warned, errors


# --------------------------------------------------------------------------- #
# Main entry point
# --------------------------------------------------------------------------- #

def run_validation() -> int:
    """Run the full validation suite and return an exit code (0 = success)."""
    if not NODES_DIR.exists():
        print(f"ERROR: nodes directory not found: {NODES_DIR}")
        return 1

    node_dirs = find_node_dirs(NODES_DIR)
    if not node_dirs:
        print(f"ERROR: no nodes found under {NODES_DIR}")
        return 1

    reports: list[NodeReport] = []
    for node_dir in node_dirs:
        reports.append(validate_node(node_dir))

    duplicate_errors = check_duplicate_ids(reports)
    orphans = find_orphan_executors(NODES_DIR)

    _, _, _, error_count = print_report(reports, duplicate_errors, orphans)

    return 1 if error_count > 0 else 0


def test_all_nodes() -> None:
    """pytest entry point — fails if any node has validation errors."""
    if not NODES_DIR.exists():
        import pytest
        pytest.skip(f"nodes directory not found: {NODES_DIR}")

    node_dirs = find_node_dirs(NODES_DIR)
    reports: list[NodeReport] = []
    for node_dir in node_dirs:
        reports.append(validate_node(node_dir))

    duplicate_errors = check_duplicate_ids(reports)
    orphans = find_orphan_executors(NODES_DIR)

    all_errors: list[str] = []
    for rpt in reports:
        for e in rpt.errors:
            all_errors.append(f"{rpt.node_name}: {e}")
    for e in duplicate_errors:
        all_errors.append(e)
    for od in orphans:
        rel = od.relative_to(NODES_DIR)
        all_errors.append(f"orphan executor.py without definition.json: {rel}")

    if all_errors:
        import pytest
        pytest.fail(
            "Node validation failed:\n" + "\n".join(f"  - {e}" for e in all_errors)
        )


if __name__ == "__main__":
    sys.exit(run_validation())
