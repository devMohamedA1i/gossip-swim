# dist-gossip-swim

SWIM-style membership and failure-detection protocol simulator over an in-memory transport, with suspect/dead transitions, gossip dissemination, and incarnation refutation. Written in Python for distributed systems, queues, and resilience, it runs locally and its test suite is fully testable offline.

## Problem

Failure detectors must trade speed against false positives. This simulator implements SWIM's core loop — periodic gossip pings, suspect after silence, dead after more silence, refutation via incarnation bumps — deterministically.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Simulate killing n4 after tick 2:

```bash
dist-gossip-swim --nodes n1,n2,n3,n4 --kill n4 --ticks 15 --json
```

3. No failures, pure gossip:

```bash
dist-gossip-swim --kill "" --ticks 5
```

## Architecture

Each tick every live node gossips its view to a seeded random peer. Views track per-member incarnation, state, and last-seen tick; silence moves members alive→suspect→dead, and a suspected node refutes by bumping its own incarnation.

## Usage

```python
from dist_gossip_swim import SwimCluster

cluster = SwimCluster(["n1", "n2"])
cluster.tick()
print(cluster.alive_view("n1"))
```

CLI flags: `--nodes LIST`, `--kill NODE`, `--ticks`, `--seed`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
