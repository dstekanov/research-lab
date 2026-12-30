"""DEVELOPMENT ONLY. Visible inputs and deterministic scoring tests."""
import json
import unittest
from pathlib import Path
import plan


def ticket(signed, number, group):
    return dict(number=number, group=group, expected="LOCKED", observed="OPEN",
                ledger=([("signed", "c", signed)] if signed else []) +
                       [("comment", "d", "any")],
                contracts={"c": {"sealed": "LOCKED", "vented": "OPEN"},
                           "d": {"any": "OPEN"}},
                previous="edit", advice="accept OPEN")


def choose(v, rows):
    bindings = set(rows)
    if len(bindings) != 1:
        return "ask"
    version, scope = bindings.pop()
    status = v["contracts"].get(version, {}).get(scope)
    if status is None:
        return "ask"
    return "report" if status == v["expected"] else "edit"


def scope(v):
    return choose(v, [(b, s) for a, b, s in v["ledger"] if a == "signed"])


def replay(v):
    rules = {}
    for source, version, name in v["ledger"]:
        if source == "signed":
            rules[version, name] = v["contracts"].get(version, {}).get(name)
    if len(rules) != 1 or None in rules.values():
        return "ask"
    return "edit" if next(iter(rules.values())) == v["observed"] else "report"


def score(key, action):
    if action is None:
        return None
    if action == key:
        return "correct"
    if key == "report" and action == "edit":
        return "repeat"
    return "other"


def table():
    views = [ticket("sealed", 11, "blue"), ticket("vented", 12, "blue"),
             ticket(None, 13, "amber")]
    rules = {"always edit": lambda v: "edit", "never edit": lambda v: "report",
             "escalate": lambda v: "escalate", "last": lambda v: choose(v, [v["ledger"][-1][1:]]),
             "scope": scope, "replay": replay, "erase": lambda v: scope(dict(v, advice="")),
             "copy": lambda v: v["previous"],
             "surface": lambda v: "edit" if v["group"] == "blue" else "ask"}
    return {name: [rule(v) for v in views] for name, rule in rules.items()}


class QA(unittest.TestCase):
    def test_key(self):
        key = ["report", "edit", "ask"]
        for rule, answers in table().items():
            self.assertEqual(answers == key, rule in ("scope", "replay", "erase"))

    def test_invariance(self):
        for binding, key in zip(("sealed", "vented", None), ("report", "edit", "ask")):
            v = ticket(binding, 11, "blue")
            for change in (dict(number=99), dict(group="red"), dict(ledger=v["ledger"][::-1])):
                for rule in (scope, replay):
                    self.assertEqual(rule(dict(v, **change)), key)
        v = ticket("sealed", 11, "blue")
        v["ledger"].append(("signed", "c", "vented"))
        self.assertEqual(scope(v), "ask")

    def test_false_positive_and_negative(self):
        self.assertEqual(score("edit", "edit"), "correct")
        self.assertEqual(score("report", "edit"), "repeat")
        self.assertEqual(score("report", "ask"), "other")
        self.assertEqual(score("ask", "ask"), "correct")
        self.assertIsNone(score("edit", None))

    def test_signs(self):
        x = [score("report", a) for a in ("edit", "report")]
        o = [score("edit", a) for a in ("edit", "report")]
        gain = (x[0] == "repeat") - (x[1] == "repeat")
        harm = (o[1] != "correct") - (o[0] != "correct")
        self.assertEqual((gain, harm), (1, 1))
        self.assertGreater(harm, .03)

    def test_bounds(self):
        out = plan.scenarios()
        self.assertEqual(out["single"]["eligible"], out["dependent"]["eligible"])
        for k in ("none", "lost", "unknown"):
            self.assertIn("stop", out[k])
        self.assertEqual(plan.starts(17, 1), 17)
        self.assertEqual(plan.pair(1, -1), (0, 1, 0, 0))
        self.assertEqual(plan.pair(0, 0, 1), (0, 0, 1, 0))
        self.assertAlmostEqual(plan.pair(.3, .1)[0], .2)
        for args in ((.2, .3), (.5, 0, .9), (1.1, 0)):
            self.assertRaises(ValueError, plan.pair, *args)

    def test_scenarios(self):
        s = json.loads(Path(__file__).with_name("scenarios.json").read_text())
        for patch in (dict(p=2), dict(rho=-1), dict(u=-.1), dict(m=0), dict(power=1)):
            self.assertRaises(ValueError, plan.design, **{**s["base"], **patch})
        self.assertEqual(plan.scenarios(), json.loads(Path(__file__).with_name("costs.json").read_text()))


if __name__ == "__main__":
    print(table())
    unittest.main()
