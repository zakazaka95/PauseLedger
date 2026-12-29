"""Local example with controlled model responses. No network or key required."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch

A, B, C, CONTRACT = ["0x" + d * 40 for d in "1234"]
ROOT = Path(__file__).resolve().parent


class UserError(Exception):
    pass


class Return:
    def __init__(self, calldata):
        self.calldata = calldata


def load(name, storage):
    mock = types.SimpleNamespace(first=None, second=None, mutate=None, phase=0, prompts=[])
    gl = types.ModuleType("genlayer")
    gl.contract = types.SimpleNamespace(Contract=object)
    gl.storage = types.SimpleNamespace(TreeMap=dict)
    gl.public = types.SimpleNamespace(write=lambda f: f, view=lambda f: f)
    gl.message = types.SimpleNamespace(sender_address=A, contract_address=CONTRACT, chain_id=61997)

    def model(prompt, response_format):
        assert response_format == "json"
        mock.prompts.append(prompt)
        return copy.deepcopy(mock.second if mock.phase and mock.second is not None else mock.first)

    def consensus(leader, validator):
        mock.phase = 0
        payload = leader()
        if mock.mutate:
            payload = json.dumps(mock.mutate(json.loads(payload)), sort_keys=True,
                                 separators=(",", ":"), ensure_ascii=False)
        mock.phase = 1
        if not validator(Return(payload)):
            raise AssertionError("Independent validator disagreed")
        return payload

    gl.vm = types.SimpleNamespace(UserError=UserError, Return=Return, run_nondet_default=consensus)
    gl.nondet = types.SimpleNamespace(exec_prompt=model)
    ty = types.ModuleType("genlayer.types")
    ty.u64, ty.__all__ = int, ["u64"]
    spec = importlib.util.spec_from_file_location(name, ROOT / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {"genlayer": gl, "genlayer.types": ty}):
        spec.loader.exec_module(m)
    contract = getattr(m, name)()
    setattr(contract, storage, {})
    return contract, gl.message, mock, m


example = json.loads((ROOT / "example.json").read_text("utf-8"))


class PauseLedgerTests(unittest.TestCase):
    def setUp(self):
        self.c, self.msg, self.ai, self.mod = load("PauseLedger", "items")
        self.ex = copy.deepcopy(example)
        self.ai.first = self.ex["labels"]

    def offer(self, target=None, cap=None):
        e = self.ex
        self.msg.sender_address = A
        i = self.c.propose(B, e["elapsed"], target if target is not None else e["target"],
                           cap if cap is not None else e["cap"], json.dumps(e["events"]))
        self.msg.sender_address = B
        return i, self.c.get_ticket(i)["hash"]

    def test_two_waits_and_one_shared_cap(self):
        i, h = self.offer()
        r = self.c.attest(i, h)
        self.assertEqual(r["decision"], self.ex["expected"]["decision"])
        self.assertEqual(r["min_active"], r["max_active"])
        self.assertEqual(r["max_active"]["active"], self.ex["expected"]["active"])
        self.assertEqual([s["excluded"] for s in r["min_active"]["intervals"]], [35, 5])
        self.assertEqual(self.ai.prompts[0], self.ai.prompts[1])
        with self.assertRaises(UserError):
            self.c.attest(i, h)

    def test_uncertain_note_flips_outcome(self):
        self.ai.first["m4"] = "UNCLEAR"
        i, h = self.offer(target=72)
        r = self.c.attest(i, h)
        self.assertEqual(r["decision"], "REVIEW")
        pin = self.c.get_ticket(i)["receipt_hash"]
        self.assertEqual(self.c.replay(i, pin, "[4]"), r["min_active"])
        self.assertEqual(self.c.replay(i, pin, "[]")["late_by"], 3)
        for bad in ("[0]", "[4,4]", "[true]"):
            with self.assertRaises(UserError):
                self.c.replay(i, pin, bad)

    def test_uncertainty_does_not_always_block(self):
        self.ai.first["m4"] = "UNCLEAR"
        self.assertEqual(self.c.attest(*self.offer(75))["decision"], "ON_TIME")
        self.assertEqual(self.c.attest(*self.offer(69))["decision"], "LATE")

    def test_last_wait_stops_at_close(self):
        self.ex["events"].pop()
        r = self.c.attest(*self.offer(cap=100))
        self.assertEqual(r["max_active"]["paused"], 35 + 22)
        self.assertEqual(self.c.attest(*self.offer(cap=0))["min_active"]["active"], 110)

    def test_order_and_schema(self):
        for events in ([{"at": 2, "staff": "x"}, {"at": 2, "reply": True}],
                       [{"at": True, "staff": "x"}], [{"at": 110, "staff": "x"}],
                       [{"at": 0, "staff": "x", "reply": True}]):
            with self.assertRaises(UserError):
                self.c.propose(B, 110, 3, 4, json.dumps(events))
        self.assertEqual(self.c.count, 0)

    def test_binds_customer_and_digest(self):
        i, h = self.offer()
        for who, pin in ((A, h), (C, h), (B, "stale")):
            self.msg.sender_address = who
            with self.assertRaises(UserError):
                self.c.attest(i, pin)
        self.assertEqual(self.ai.prompts, [])

    def test_disagreement_or_missing_note_never_commits(self):
        i, h = self.offer()
        self.ai.second = {**self.ai.first, "m0": "INFO"}
        with self.assertRaises(AssertionError):
            self.c.attest(i, h)
        self.ai.second = None
        del self.ai.first["m4"]
        with self.assertRaises(UserError):
            self.c.attest(i, h)
        self.assertEqual(self.c.get_ticket(i)["status"], "PROPOSED")

    def test_exhaustive_bounds(self):
        import itertools
        lock = {"events": [{"at": i * 4, "staff": "x"} if i != 2
                           else {"at": 8, "reply": True} for i in range(5)],
                "end": 27, "target": 13, "cap": 15}
        keys = [0, 1, 3, 4]
        for row in itertools.product(["ASK", "INFO", "UNCLEAR"], repeat=4):
            labels = dict(zip(["m0", "m1", "m3", "m4"], row))
            r = self.mod.assess(lock, labels)
            values = []
            for flags in itertools.product([False, True], repeat=row.count("UNCLEAR")):
                bits = iter(flags)
                starts = {i for i, v in zip(keys, row) if v == "ASK" or (v == "UNCLEAR" and next(bits))}
                paused = sum(any(4*i <= t and (i > 2 or t < 8) for i in starts) for t in range(27))
                values.append(27 - min(15, paused))
            self.assertEqual((r["min_active"]["active"], r["max_active"]["active"]),
                             (min(values), max(values)))


if __name__ == "__main__":
    unittest.main()
