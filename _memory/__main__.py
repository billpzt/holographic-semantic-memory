"""Run from the project root with python -m _memory."""
import argparse
import json
from ._tools.instances import load_instances, save_instance
from ._tools.reconstruct import validate_catalog
from ._engine.index import recall


def parse_slots(values):
    slots = {}
    for value in values:
        role, sep, key = value.partition("=")
        if not sep or not role.isidentifier() or not key or role in slots:
            raise ValueError(f"Expected a unique role=tk_token, got {value!r}")
        slots[role] = key
    return slots


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="directory containing _memory")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate")
    view = commands.add_parser("visualize", help="write an offline, interactive HTML snapshot")
    view.add_argument("path", help="new .html file (contains the selected data)")
    view.add_argument("--demo", action="store_true", help="use examples instead of saved events")
    view.add_argument("--dimensions", type=int, default=4096)
    ingest = commands.add_parser("ingest")
    ingest.add_argument("id")
    ingest.add_argument("pattern")
    ingest.add_argument("slots", nargs="+")
    ingest.add_argument("--source", default="manual")
    search = commands.add_parser("recall")
    search.add_argument("slots", nargs="*")
    search.add_argument("--token")
    search.add_argument("--exact", action="store_true", help="literal matches only")
    search.add_argument("--limit", type=int, default=5)
    search.add_argument("--bins", type=int)
    for sub in (search, commands.add_parser("rebuild")):
        sub.add_argument("--dimensions", type=int, default=4096)
    args = parser.parse_args()
    try:
        if args.command == "visualize":
            from ._tools.visualize import export_html
            target = export_html(args.path, args.root, args.dimensions, args.demo)
            print(f"Open {target} in a browser. The file includes the displayed records.")
        elif args.command == "validate":
            validate_catalog(args.root)
            print(f"Valid catalog and {len(load_instances(args.root))} memories")
        elif args.command == "ingest":
            validate_catalog(args.root)
            save_instance(args.id, args.pattern, parse_slots(args.slots), args.root,
                          metadata={"source": args.source})
            print(f"Saved {args.id}")
        elif args.command == "rebuild":
            recall(root_dir=args.root, dimensions=args.dimensions, rebuild=True)
            print("Rebuilt episodic field")
        else:
            if args.exact and args.bins is not None:
                raise ValueError("--bins only applies to Fourier recall")
            rows = recall(parse_slots(args.slots), args.token, root_dir=args.root,
                          dimensions=args.dimensions, bins=args.bins,
                          exact=args.exact, limit=args.limit)
            print(json.dumps(rows, indent=2, ensure_ascii=False))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
