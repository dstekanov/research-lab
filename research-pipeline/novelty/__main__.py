"""Read a public evidence packet on stdin. Write only to stdout."""

import argparse
import json
import sys

from . import assess, loads
from .render import render
from .review import brief, challenge, handoff
from .search import queries, retrieve


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--format", choices=("json", "markdown", "html"))
    mode.add_argument("--role", choices=("scout", "assess", "strategy"))
    mode.add_argument("--queries", action="store_true")
    mode.add_argument("--brief", action="store_true")
    mode.add_argument("--catalog")
    mode.add_argument("--challenge")
    args = parser.parse_args()
    code = 0
    try:
        packet = loads(sys.stdin.buffer.read(1_000_001))
        if args.catalog or args.challenge:
            with open(args.catalog or args.challenge, "rb") as stream:
                other = loads(stream.read(1_000_001))
            result = (retrieve(queries(packet), other) if args.catalog
                      else challenge(packet, other))
        elif args.queries or args.brief:
            result = queries(packet) if args.queries else brief(packet)
        else:
            result = assess(packet)
            code = int(result["decision"] in ("BLOCKED", "INCONCLUSIVE"))
            if args.role:
                result = handoff(result, args.role)
            elif args.format in ("html", "markdown"):
                print(render(result, args.format))
                return code
        print(json.dumps(result, indent=2, sort_keys=True))
    except (ValueError, OverflowError, OSError):
        print("Invalid or unreadable novelty input.", file=sys.stderr)
        return 2
    return code


if __name__ == "__main__":
    sys.exit(main())
