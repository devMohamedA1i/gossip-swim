from dist_gossip_swim import SwimCluster
from dist_gossip_swim.cli import main


def test_failure_detected_and_gossiped():
    cluster = SwimCluster(["n1", "n2", "n3"], seed=1)
    cluster.tick()
    cluster.kill("n3")
    for _ in range(12):
        cluster.tick()
    assert cluster.state_of("n1", "n3") == "dead"
    assert "n3" not in cluster.alive_view("n1")
    assert any(e["state"] == "suspect" for e in cluster.events)


def test_refute_restores_alive():
    cluster = SwimCluster(["n1", "n2"], seed=1)
    cluster.members["n2"]["n2"]["state"] = "suspect"
    cluster.refute("n2", "n2")
    assert cluster.state_of("n2", "n2") == "alive"
    assert cluster.members["n2"]["n2"]["incarnation"] == 1


def test_cli(capsys):
    assert main(["--nodes", "n1,n2,n3", "--kill", "n3", "--ticks", "12", "--json"]) == 0
    assert '"alive_view"' in capsys.readouterr().out
