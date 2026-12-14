"""SWIM-style failure detection and membership gossip simulator."""

from __future__ import annotations

import random


class SwimCluster:
    def __init__(self, node_ids, seed=42, suspect_after=3, dead_after=6):
        self.rng = random.Random(seed)
        self.suspect_after = int(suspect_after)
        self.dead_after = int(dead_after)
        self.now = 0
        self.alive_nodes = set(node_ids)
        self.members = {}
        self.events = []
        for node in node_ids:
            self.members[node] = {
                member: {"incarnation": 0, "state": "alive", "last_seen": 0, "suspect_since": None}
                for member in node_ids
            }
            self.members[node][node]["last_seen"] = 0

    def _record(self, observer, member, state):
        entry = self.members[observer][member]
        if entry["state"] != state:
            entry["state"] = state
            self.events.append(
                {"tick": self.now, "observer": observer, "member": member, "state": state}
            )

    def kill(self, node_id):
        self.alive_nodes.discard(node_id)

    def revive(self, node_id):
        self.alive_nodes.add(node_id)

    def gossip_round(self):
        actors = sorted(self.alive_nodes)
        for node in actors:
            peers = [p for p in actors if p != node]
            if not peers:
                continue
            peer = self.rng.choice(peers)
            for member, info in list(self.members[node].items()):
                entry = self.members[peer].setdefault(
                    member,
                    {"incarnation": 0, "state": "alive", "last_seen": 0, "suspect_since": None},
                )
                if info["incarnation"] > entry["incarnation"]:
                    self.members[peer][member] = dict(info)
                    if info["state"] != "alive":
                        self._record(peer, member, info["state"])
            self.members[peer][node]["last_seen"] = self.now
            self.members[node][node]["last_seen"] = self.now

    def refute(self, node_id, member):
        own = self.members[node_id][node_id]
        if member == node_id and self.members[node_id][node_id]["state"] != "alive":
            own["incarnation"] += 1
            own["state"] = "alive"
            own["suspect_since"] = None
            own["last_seen"] = self.now
            self.events.append(
                {"tick": self.now, "observer": node_id, "member": node_id, "state": "refuted"}
            )

    def tick(self):
        self.now += 1
        self.gossip_round()
        for node in sorted(self.alive_nodes):
            view = self.members[node]
            view[node]["state"] = "alive"
            view[node]["last_seen"] = self.now
            for member, info in view.items():
                if member == node or info["state"] == "dead":
                    continue
                silent_for = self.now - info["last_seen"]
                if info["state"] == "alive" and silent_for >= self.suspect_after:
                    info["state"] = "suspect"
                    info["suspect_since"] = self.now
                    self.events.append(
                        {"tick": self.now, "observer": node, "member": member, "state": "suspect"}
                    )
                elif (
                    info["state"] == "suspect"
                    and info["suspect_since"] is not None
                    and self.now - info["suspect_since"] >= self.dead_after - self.suspect_after
                ):
                    info["state"] = "dead"
                    self.events.append(
                        {"tick": self.now, "observer": node, "member": member, "state": "dead"}
                    )
        return self.now

    def state_of(self, observer, member):
        return self.members[observer][member]["state"]

    def alive_view(self, observer):
        return sorted(m for m, info in self.members[observer].items() if info["state"] == "alive")
