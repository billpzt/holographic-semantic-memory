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
    ingest.add_argument("--importance", type=float, default=0.5)
    boost = commands.add_parser("reinforce", help="record a deliberate reinforcement today")
    boost.add_argument("id")
    commands.add_parser("consolidate", help="show the recurring patterns used by recall")
    abstract = commands.add_parser("abstract", help="derive category patterns with cited evidence")
    abstract.add_argument("--min-support", type=int, default=2)
    abstract.add_argument("--token", help="filter by context token or inferred category")
    abstract.add_argument("--output", help="new private JSON snapshot including source information")
    concepts = commands.add_parser("concepts", help="discover proposed concepts with evidence")
    concepts.add_argument("--min-members", type=int, default=2)
    concepts.add_argument("--token", help="filter by member, context or proposal ID")
    evaluate = commands.add_parser("evaluate", help="score current concepts without saving them")
    evaluate.add_argument("--token", help="filter by member, context or concept ID")
    evaluate.add_argument("--decision", choices=("retain", "monitor", "review"))
    propose = commands.add_parser("propose", help="save a private Markdown proposal for review")
    propose.add_argument("id")
    search = commands.add_parser("recall")
    search.add_argument("--concept", help="rank memories using a currently supported concept ID")
    search.add_argument("slots", nargs="*")
    search.add_argument("--token")
    search.add_argument("--exact", action="store_true", help="literal matches only")
    search.add_argument("--limit", type=int, default=5)
    search.add_argument("--no-consolidation", action="store_true")
    search.add_argument("--as-of", help="evaluate weights on a UTC date (YYYY-MM-DD)")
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
            from ._engine.dynamics import state_for
            records = load_instances(args.root)
            state_for(records, args.root)
            print(f"Valid catalog and {len(records)} memories")
        elif args.command == "ingest":
            validate_catalog(args.root)
            save_instance(args.id, args.pattern, parse_slots(args.slots), args.root,
                          metadata={"source": args.source, "importance": args.importance})
            print(f"Saved {args.id}")
        elif args.command == "reinforce":
            from ._engine.dynamics import reinforce
            validate_catalog(args.root)
            reinforce(args.id, args.root)
            print(f"Reinforced {args.id}")
        elif args.command == "evaluate":
            from ._tools.concept_report import report
            scores = [dict(id=c["id"], label=c["label"], **c["evaluation"])
                      for c in report(args.root, token=args.token)
                      if not args.decision or args.decision == c["evaluation"]["decision"]]
            print(json.dumps(scores, indent=2))
        elif args.command == "concepts":
            from ._tools.concept_report import report
            print(json.dumps(report(args.root, args.min_members, args.token), indent=2))
        elif args.command == "propose":
            from ._tools.concept_report import save_proposal
            print(save_proposal(args.id, args.root))
        elif args.command == "abstract":
            from ._tools.hypotheses import report
            result = report(args.root, args.min_support, args.token)
            text = json.dumps(result, ensure_ascii=not args.output, indent=2)
            if args.output:
                with open(args.output, "x", encoding="utf-8") as out:
                    out.write(text + "\n")
                print(f"Saved {len(result)} hypotheses and source details to {args.output}")
            else:
                print(text)
        elif args.command == "consolidate":
            from ._engine.consolidation import consolidate
            validate_catalog(args.root)
            print(json.dumps(consolidate(load_instances(args.root)), indent=2))
        elif args.command == "rebuild":
            recall(root_dir=args.root, dimensions=args.dimensions, rebuild=True)
            print("Rebuilt episodic field")
        else:
            if args.exact and (args.bins is not None or args.as_of or args.no_consolidation):
                raise ValueError("Bin and memory weighting options only apply to Fourier recall")
            rows = recall(parse_slots(args.slots), args.token, root_dir=args.root,
                          dimensions=args.dimensions, bins=args.bins,
                          exact=args.exact, limit=args.limit, as_of=args.as_of,
                          consolidated=not args.no_consolidation, concept=args.concept)
            print(json.dumps(rows, indent=2, ensure_ascii=False))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
