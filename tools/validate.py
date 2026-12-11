# -*- coding: utf-8 -*-
"""Static validator for MAATree Project Interface V2 and Pipeline JSON files."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
PREFIX_RE = re.compile(r"^(?:\[(?:JumpBack|Anchor)\])+")


def load_json(path: Path) -> Any:
    """Load and parse a UTF-8 JSON/JSONC file (comments & trailing commas)."""
    text = path.read_text(encoding="utf-8-sig")
    # Strip // and /* */ comments outside strings, then trailing commas
    out: list[str] = []
    i, n = 0, len(text)
    in_str = False
    while i < n:
        ch = text[i]
        if in_str:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if ch == '"':
                in_str = False
            i += 1
        elif ch == '"':
            in_str = True
            out.append(ch)
            i += 1
        elif text[i : i + 2] == "//":
            nl = text.find("\n", i)
            i = n if nl == -1 else nl
        elif text[i : i + 2] == "/*":
            end = text.find("*/", i + 2)
            i = n if end == -1 else end + 2
        else:
            out.append(ch)
            i += 1
    cleaned = re.sub(r",(\s*[}\]])", r"\1", "".join(out))
    return json.loads(cleaned)


def strip_node_prefix(ref: str) -> tuple[bool, str]:
    """Return (is_anchor, bare_node_name) for a pipeline transition reference."""
    is_anchor = "[Anchor]" in ref
    return is_anchor, PREFIX_RE.sub("", ref)


def as_list(value: Any) -> list[Any]:
    """Normalize a single value or list into a list."""
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def collect_templates(node: dict[str, Any]) -> list[str]:
    """Extract all template paths from flat or object-form recognition definitions."""
    templates: list[str] = []
    if "template" in node:
        templates.extend(as_list(node["template"]))
    rec = node.get("recognition")
    if isinstance(rec, dict):
        param = rec.get("param", {})
        if isinstance(param, dict):
            if "template" in param:
                templates.extend(as_list(param["template"]))
            for sub_key in ("all_of", "any_of"):
                for sub in param.get(sub_key, []):
                    if isinstance(sub, dict):
                        templates.extend(collect_templates(sub))
    return [t for t in templates if isinstance(t, str)]


def load_pipeline_bundle(
    resource_dirs: list[Path],
) -> tuple[dict[str, dict[str, Any]], list[Path], list[str]]:
    """Merge pipeline JSONs across resource layers and return (nodes, image_dirs, errors)."""
    nodes: dict[str, dict[str, Any]] = {}
    image_dirs: list[Path] = []
    errors: list[str] = []

    for rdir in resource_dirs:
        if not rdir.is_dir():
            errors.append(f"Missing resource directory: {rdir}")
            continue
        img_dir = rdir / "image"
        if img_dir.is_dir():
            image_dirs.append(img_dir)
        pdir = rdir / "pipeline"
        if not pdir.is_dir():
            continue
        for pfile in sorted(pdir.rglob("*.json")):
            try:
                data = load_json(pfile)
            except Exception as exc:
                errors.append(f"Invalid JSON in {pfile}: {exc}")
                continue
            if not isinstance(data, dict):
                errors.append(f"Pipeline root must be an object: {pfile}")
                continue
            for node_name, node_def in data.items():
                if not isinstance(node_def, dict):
                    errors.append(f"Node {node_name!r} in {pfile} must be an object")
                    continue
                nodes[node_name] = node_def

    return nodes, image_dirs, errors


def collect_interface() -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, dict[str, Any]], list[str]]:
    """Load interface.json and all imported task/option files."""
    iface_path = ASSETS / "interface.json"
    errors: list[str] = []
    iface = load_json(iface_path)

    tasks: list[dict[str, Any]] = list(iface.get("task", []))
    options: dict[str, dict[str, Any]] = dict(iface.get("option", {}))

    for imp in iface.get("import", []):
        imp_path = ASSETS / imp
        if not imp_path.is_file():
            errors.append(f"Missing imported interface file: {imp_path}")
            continue
        try:
            sub = load_json(imp_path)
        except Exception as exc:
            errors.append(f"Invalid JSON in {imp_path}: {exc}")
            continue
        tasks.extend(sub.get("task", []))
        options.update(sub.get("option", {}))

    return iface, tasks, options, errors


def validate_interface_refs(
    iface: dict[str, Any],
    tasks: list[dict[str, Any]],
    options: dict[str, dict[str, Any]],
    nodes: dict[str, dict[str, Any]],
) -> list[str]:
    """Validate task entries, option references, presets, and controller paths."""
    errors: list[str] = []
    task_map = {t["name"]: t for t in tasks if "name" in t}

    for task in tasks:
        tname = task.get("name", "<unnamed>")
        entry = task.get("entry")
        if not entry or entry not in nodes:
            errors.append(f"Task {tname!r} entry {entry!r} not found in pipeline")
        for opt_name in task.get("option", []):
            if opt_name not in options:
                errors.append(f"Task {tname!r} references missing option {opt_name!r}")

    for opt_name, opt_def in options.items():
        for case in opt_def.get("cases", []):
            for sub_opt in case.get("option", []):
                if sub_opt not in options:
                    errors.append(
                        f"Option {opt_name!r} case {case.get('name')!r} references missing option {sub_opt!r}"
                    )

    for preset in iface.get("preset", []):
        pname = preset.get("name", "<unnamed>")
        for ptask in preset.get("task", []):
            tname = ptask.get("name")
            if tname not in task_map:
                errors.append(f"Preset {pname!r} references unknown task {tname!r}")
                continue
            for opt_name, val in ptask.get("option", {}).items():
                if opt_name not in options:
                    errors.append(f"Preset {pname!r} task {tname!r} references unknown option {opt_name!r}")
                    continue
                opt_def = options[opt_name]
                if "cases" in opt_def and isinstance(val, str):
                    valid_cases = {c.get("name") for c in opt_def["cases"]}
                    if val not in valid_cases:
                        errors.append(
                            f"Preset {pname!r} option {opt_name!r} value {val!r} not in {sorted(valid_cases)}"
                        )

    return errors


def validate_pipeline_graph(
    nodes: dict[str, dict[str, Any]],
    image_dirs: list[Path],
) -> list[str]:
    """Validate node transition targets and template image files."""
    errors: list[str] = []

    for node_name, node_def in nodes.items():
        for field in ("next", "on_error", "interrupt"):
            for raw_ref in as_list(node_def.get(field)):
                if not isinstance(raw_ref, str):
                    errors.append(f"Node {node_name!r}.{field} contains non-string ref: {raw_ref!r}")
                    continue
                is_anchor, target = strip_node_prefix(raw_ref)
                if not target or is_anchor:
                    continue
                if target not in nodes:
                    errors.append(f"Node {node_name!r}.{field} references missing node {target!r}")

        for tpl in collect_templates(node_def):
            if not any((img_dir / tpl).is_file() for img_dir in image_dirs):
                errors.append(f"Node {node_name!r} missing template image: {tpl}")

    return errors


def main() -> int:
    iface, tasks, options, errors = collect_interface()

    base_paths = [ASSETS / p for p in iface.get("resource", [{}])[0].get("path", ["resource/base"])]
    extra_paths = []
    for ctrl in iface.get("controller", []):
        for rel in ctrl.get("attach_resource_path", []):
            extra_paths.append(ASSETS / rel)

    nodes, image_dirs, load_errors = load_pipeline_bundle(base_paths + extra_paths)
    errors.extend(load_errors)
    errors.extend(validate_interface_refs(iface, tasks, options, nodes))
    errors.extend(validate_pipeline_graph(nodes, image_dirs))

    # Also validate any additional resource layers (e.g., bilibili)
    for res in iface.get("resource", [])[1:]:
        rpaths = [ASSETS / p for p in res.get("path", [])]
        rnodes, rimgs, rerrs = load_pipeline_bundle(rpaths + extra_paths)
        errors.extend(rerrs)
        errors.extend(validate_interface_refs(iface, tasks, options, rnodes))
        errors.extend(validate_pipeline_graph(rnodes, rimgs))

    if errors:
        print(f"[FAIL] Found {len(errors)} validation error(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"[OK] Validated {len(tasks)} tasks, {len(options)} options, {len(nodes)} pipeline nodes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
