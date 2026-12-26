"""Inspect or explicitly create a composite semantic token."""
from __future__ import annotations

import argparse
from pathlib import Path

try:
    from .reconstruct import TOKEN_ID, _decomposition, load_token
except ImportError:  # direct script execution
    from reconstruct import TOKEN_ID, _decomposition, load_token


def create_or_update_token(token_id: str, decomposes_to: list[str], root_dir=".", *, force=False):
    """Write a token only when explicitly requested; refuse accidental replacement."""
    if not TOKEN_ID.fullmatch(token_id):
        raise ValueError(f"Invalid token id: {token_id!r}")
    if not decomposes_to:
        raise ValueError("Composite token needs at least one decomposes_to component")
    pending = list(decomposes_to)
    seen = set()
    while pending:
        current = pending.pop()
        if current == token_id:
            raise ValueError(f"Creating {token_id} would introduce a decomposition cycle")
        if current not in seen:
            seen.add(current)
            pending.extend(load_token(current, root_dir)["decomposes_to"])
    path = Path(root_dir) / "_memory" / "_agent" / "tokens" / f"{token_id}.md"
    if path.exists() and not force:
        raise FileExistsError(f"Refusing to overwrite {path}; pass force=True to replace it")
    path.parent.mkdir(parents=True, exist_ok=True)
    content = ("---\n" f"id: {token_id}\n" "type: semantic_token\n" "is_base: false\n"
               f"decomposes_to: [{', '.join(decomposes_to)}]\n" "is_a: []\n" "associated_with: []\n"
               f"aliases: [{token_id[3:]}]\n" "---\n" f"# {token_id[3:].replace('_', ' ').upper()}\n")
    with path.open("w" if force else "x", encoding="utf-8") as file:
        file.write(content)
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("token_id", help="token to inspect, for example tk_volcano")
    parser.add_argument("--root", default=".", help="HSM project root")
    parser.add_argument("--create", action="store_true", help="create a composite token instead of inspecting")
    parser.add_argument("--component", action="append", default=[], help="component token id (repeatable with --create)")
    parser.add_argument("--force", action="store_true", help="replace an existing agent token when creating")
    args = parser.parse_args(argv)
    if args.create:
        path = create_or_update_token(args.token_id, args.component, args.root, force=args.force)
        print(f"Created {path}")
    else:
        if args.component or args.force:
            parser.error("--component and --force require --create")
        print(" + ".join(_decomposition(args.token_id, args.root)))


if __name__ == "__main__":
    main()
