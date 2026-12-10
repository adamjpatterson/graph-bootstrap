"""Regression checks for the graph's structural execution contract."""
from pathlib import Path
import shutil
import tempfile
import unittest

from rdflib import Graph, Literal

from validate import Q, validate

ROOT = Path(__file__).resolve().parent


class ValidationTests(unittest.TestCase):
    def test_repository_is_valid(self):
        self.assertGreater(validate(ROOT), 0)

    def test_structural_errors_are_rejected(self):
        def jump(graph):
            graph.set((Q.Select, Q.next, Q.Yield))

        def verbose(graph):
            graph.set((Q.Orient, Q.procedure, Literal("word " * 41)))

        def empty_output(graph):
            graph.remove((Q.Act, Q.writes, None))

        def invalid_input(graph):
            graph.add((Q.Compare, Q.reads, Q.Yield))

        def broken_handoff(graph):
            graph.remove((Q.Compare, Q.writes, Q.Assessment))
            graph.add((Q.Revise, Q.reads, Q.Evidence))

        cases = [
            ("branch", lambda g: g.add((Q.Revise, Q.next, Q.Act)), "exact path"),
            ("jump", jump, "exact path"),
            ("missing procedure", lambda g: g.remove((Q.Act, Q.procedure, None)),
             "one procedure"),
            ("verbose procedure", verbose, "1–40 words"),
            ("missing checkpoint", lambda g: g.remove((Q.Act, Q.checkpoint, None)),
             "checkpoint"),
            ("undefined term", lambda g: g.add((Q.Graph, Q.includes, Q.Unknown)),
             "Undefined"),
            ("empty output", empty_output, "inputs and outputs"),
            ("invalid input", invalid_input, "invalid input"),
            ("assessment bypass", broken_handoff, "Missing result handoff"),
        ]
        for label, mutate, message in cases:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as temp:
                folder = Path(temp)
                for name in ("graph.ttl", "bootstrap.txt", "README.md"):
                    shutil.copy2(ROOT / name, folder / name)
                graph = Graph().parse(folder / "graph.ttl", format="turtle")
                mutate(graph)
                graph.serialize(folder / "graph.ttl", format="turtle")
                with self.assertRaisesRegex(ValueError, message):
                    validate(folder)

    def test_mismatched_bootstrap_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for name in ("graph.ttl", "bootstrap.txt", "README.md"):
                shutil.copy2(ROOT / name, folder / name)
            (folder / "bootstrap.txt").write_text("Different prompt.\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "does not match"):
                validate(folder)


if __name__ == "__main__":
    unittest.main()
