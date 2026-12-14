"""CLI for dist-gossip-swim."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import SwimCluster


def build_parser():
    p = argparse.ArgumentParser(
        prog="dist-gossip-swim", description="Simulate SWIM failure detection over gossip."
    )
    p.add_argument("--nodes", default="n1,n2,n3,n4")
    p.add_argument("--kill", default="n4", help="node to kill at tick 2 (empty: none)")
    p.add_argument("--ticks", type=int, default=15)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    nodes = [n.strip() for n in args.nodes.split(",") if n.strip()]
    cluster = SwimCluster(nodes, seed=args.seed)
    for tick in range(args.ticks):
        if tick == 2 and args.kill:
            cluster.kill(args.kill)
        cluster.tick()
    first = nodes[0]
    result = {"events": cluster.events, "alive_view": cluster.alive_view(first)}
    print(
        json.dumps(result, indent=2) if args.json else f"alive from {first}: {result['alive_view']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
