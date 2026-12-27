"""Print a private manifest or a compact Scout section to stdout."""
import argparse
import json
import sys

from . import discover, transport
from .adapters import KINDS, PROVIDERS
from .scout import investigate, scout_section


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["search", "known", "scout"])
    parser.add_argument("--live", action="store_true", help="anonymous public metadata only")
    parser.add_argument("--cache", action="store_true", help="refresh live or replay offline")
    parser.add_argument("--timeout", type=int, default=12)
    parser.add_argument("--retries", type=int, default=0)
    parser.add_argument("--markdown", action="store_true")
    for key in KINDS:
        parser.add_argument("--" + key)
    parser.add_argument("--size", type=int)
    parser.add_argument("--version", action="append", default=[], metavar="PROVIDER=LABEL")
    parser.add_argument("--provider", action="append", choices=PROVIDERS)
    parser.add_argument("--official-stdin", action="store_true", help="reviewed JSON array")
    args = parser.parse_args(argv)
    seeds = {k: vars(args)[k] for k in KINDS if vars(args)[k] is not None}
    try:
        reader = transport.Reader(online=args.live, timeout=args.timeout, retries=args.retries,
                                  cache=args.cache or (args.mode == "scout" and not args.live))
        if args.mode == "scout":
            official = []
            if args.official_stdin:
                official = json.loads(transport.read_limited(sys.stdin.buffer).decode(),
                                      object_pairs_hook=transport.unique,
                                      parse_constant=transport.invalid_number)
            versions = dict(entry.split("=", 1) for entry in args.version)
            if len(versions) != len(args.version):
                parser.error("duplicate version")
            report = investigate(seeds, providers=args.provider or PROVIDERS, reader=reader,
                                 official=official, size=args.size, versions=versions)
            success = bool(report["candidates"])
        else:
            if seeds or args.size is not None or args.version or args.provider or args.official_stdin:
                parser.error("search parameters require scout mode")
            report = discover(known=5034463 if args.mode == "known" else None,
                              reader=reader if args.live or args.cache else transport.replay)
            report["source"] = "live" if args.live else "cache" if args.cache else "saved_probes"
            success = any(row["pins_agree"] and row["provider"] == "zenodo"
                          for row in report["candidates"])
    except (ValueError, OSError, RecursionError, transport.Failure):
        parser.error("invalid evidence, catalog or transport settings")
    print(scout_section(report) if args.markdown else json.dumps(report, indent=2))
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
