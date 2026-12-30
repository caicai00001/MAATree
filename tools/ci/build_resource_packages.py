"""Build resource-only full and incremental patch zip packages for MAATree.

Follows the MirrorChyan Incremental.md / MFAAvalonia VersionChecker schema:
- Full resource package: interface.json + interface/ + resource/
- Incremental patch package: changes.json (added, modified, deleted, added_dir,
  deleted_dir) + updated interface.json + changed files under interface/ and resource/.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = ROOT / "assets"
DEFAULT_REPO_URL = "https://github.com/caicai00001/MAATree"


def render_interface_json(tag: str, repo_url: str) -> bytes:
    with (ASSETS_DIR / "interface.json").open("r", encoding="utf-8") as f:
        data = json.load(f)
    data["name"] = "MAATree"
    data["custom_title"] = f"树批小助手{tag}"
    data["url"] = repo_url
    data["version"] = tag
    return (json.dumps(data, ensure_ascii=False, indent=4) + "\n").encode("utf-8")


def add_dir_to_zip(
    zf: zipfile.ZipFile,
    src_dir: Path,
    arc_prefix: str,
    exclude_prefixes: tuple[str, ...] = (),
) -> None:
    if not src_dir.exists():
        return
    for path in sorted(src_dir.rglob("*")):
        if path.is_file():
            rel = path.relative_to(src_dir).as_posix()
            arc_name = f"{arc_prefix}/{rel}"
            if any(arc_name.startswith(p) for p in exclude_prefixes):
                continue
            zf.write(path, arc_name)


def build_full_resource_zip(out_dir: Path, tag: str, interface_bytes: bytes) -> Path:
    zip_path = out_dir / f"MAATree-resource-{tag}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("interface.json", interface_bytes)
        add_dir_to_zip(zf, ASSETS_DIR / "resource", "resource")
        add_dir_to_zip(zf, ASSETS_DIR / "interface", "interface")
    return zip_path


def find_prev_tag(target_ref: str) -> str | None:
    proc = subprocess.run(
        ["git", "describe", "--tags", "--abbrev=0", f"{target_ref}^"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        return None
    prev = proc.stdout.strip()
    return prev or None


def map_asset_path(git_path: str) -> str | None:
    if git_path.startswith("assets/resource/"):
        return git_path.removeprefix("assets/")
    if git_path.startswith("assets/interface/"):
        return git_path.removeprefix("assets/")
    return None


def build_patch_zip(
    out_dir: Path,
    tag: str,
    prev_tag: str,
    target_ref: str,
    interface_bytes: bytes,
) -> Path:
    proc = subprocess.run(
        [
            "git",
            "-c",
            "core.quotepath=false",
            "diff",
            "--no-renames",
            "--name-status",
            "-z",
            prev_tag,
            target_ref,
            "--",
            "assets/resource",
            "assets/interface",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )

    added: list[str] = []
    modified: list[str] = ["interface.json"]
    deleted: list[str] = []
    added_dirs: set[str] = set()

    # `-z` keeps non-ASCII paths verbatim (UTF-8) and avoids tab/quote parsing issues:
    # each entry is a NUL-terminated status token followed by a NUL-terminated path.
    tokens = proc.stdout.split("\0")
    if tokens and tokens[-1] == "":
        tokens.pop()
    if len(tokens) % 2 != 0:
        raise ValueError(f"unexpected git diff --name-status -z output: {tokens!r}")

    for status_token, git_path in zip(tokens[0::2], tokens[1::2]):
        status = status_token.strip()
        rel_path = map_asset_path(git_path)
        if not rel_path:
            continue
        if status == "A":
            added.append(rel_path)
            parent = Path(rel_path).parent.as_posix()
            if parent and parent != ".":
                added_dirs.add(parent)
        elif status == "M":
            modified.append(rel_path)
        elif status == "D":
            deleted.append(rel_path)

    changes: dict[str, list[str]] = {}
    if added:
        changes["added"] = sorted(added)
    if modified:
        changes["modified"] = sorted(set(modified))
    if deleted:
        changes["deleted"] = sorted(deleted)
    if added_dirs:
        changes["added_dir"] = sorted(added_dirs)

    zip_path = out_dir / f"MAATree-resource-patch-{tag}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            "changes.json",
            (json.dumps(changes, ensure_ascii=False, indent=2) + "\n").encode("utf-8"),
        )
        zf.writestr("interface.json", interface_bytes)
        for rel_path in sorted(set(added + [p for p in modified if p != "interface.json"])):
            src = ASSETS_DIR / rel_path
            if src.is_file():
                zf.write(src, rel_path)
    return zip_path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--target-ref", default="HEAD")
    parser.add_argument("--prev-tag", default=None)
    parser.add_argument("--repo-url", default=DEFAULT_REPO_URL)
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    interface_bytes = render_interface_json(args.tag, args.repo_url)

    full_zip = build_full_resource_zip(out_dir, args.tag, interface_bytes)
    print(f"[resource] built {full_zip} ({full_zip.stat().st_size} bytes)")

    prev_tag = args.prev_tag or find_prev_tag(args.target_ref)
    if prev_tag:
        patch_zip = build_patch_zip(
            out_dir, args.tag, prev_tag, args.target_ref, interface_bytes
        )
        print(
            f"[patch] built {patch_zip} against {prev_tag} "
            f"({patch_zip.stat().st_size} bytes)"
        )
    else:
        print("[patch] skipped (no previous tag found)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
