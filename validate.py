"""Validate the repository graph and bootstrap text; run with Python 3.10+."""
from pathlib import Path
import re
import sys

from rdflib import Graph, Literal, Namespace, RDF, URIRef

Q = Namespace("urn:directed-inquiry:")


def validate(root: Path) -> int:
    """Raise ValueError on an invalid graph or mismatched bootstrap prompt."""
    try:
        graph = Graph().parse(root / "graph.ttl", format="turtle")
    except Exception as error:
        raise ValueError(f"Turtle parsing failed: {error}") from error

    local = {term for triple in graph for term in triple
             if isinstance(term, URIRef) and str(term).startswith(str(Q))}
    if not local:
        raise ValueError("No local vocabulary found.")
    undefined = local - set(graph.subjects(RDF.type, None))
    if undefined:
        raise ValueError("Undefined local terms: " + ", ".join(sorted(map(str, undefined))))

    # Incidence connectivity includes predicate terms as well as subjects/objects.
    neighbors = {term: set() for term in local}
    for triple in graph:
        terms = set(triple) & local
        for term in terms:
            neighbors[term].update(terms - {term})
    seen = set()
    pending = [Q.Graph] if Q.Graph in local else []
    while pending:
        term = pending.pop()
        if term not in seen:
            seen.add(term)
            pending.extend(neighbors[term] - seen)
    if seen != local:
        raise ValueError("Local terms are not connected to q:Graph: "
                         + ", ".join(sorted(map(str, local - seen))))

    entries = list(graph.objects(Q.Graph, Q.entry))
    if entries != [Q.Bootstrap]:
        raise ValueError("q:Graph must have exactly one entry: q:Bootstrap.")
    for predicate in (Q.entry, Q.next):
        for target in graph.objects(None, predicate):
            if (target, RDF.type, Q.Operation) not in graph:
                raise ValueError(f"{predicate.n3()} targets a non-operation: {target.n3()}")

    path = [Q.Bootstrap, Q.Orient, Q.Select, Q.Act, Q.Compare, Q.Revise, Q.Yield]
    if set(graph.subjects(RDF.type, Q.Operation)) != set(path):
        raise ValueError("Operations must match the prescribed path exactly.")
    expected_edges = set(zip(path, path[1:] + [Q.Orient]))
    if set(graph.subject_objects(Q.next)) != expected_edges:
        raise ValueError("q:next must define the exact path with one successor per operation.")
    for operation in path:
        procedures = list(graph.objects(operation, Q.procedure))
        if len(procedures) != 1 or not isinstance(procedures[0], Literal):
            raise ValueError(f"{operation} must have one procedure literal.")
        if not str(procedures[0]).strip() or len(str(procedures[0]).split()) > 40:
            raise ValueError(f"{operation} procedure must contain 1–40 words.")
        headings = list(graph.objects(operation, Q.checkpoint))
        if headings != [Literal(str(operation).removeprefix(str(Q)))]:
            raise ValueError(f"{operation} must have its matching checkpoint heading.")

    for operation in path:
        inputs = set(graph.objects(operation, Q.reads))
        outputs = set(graph.objects(operation, Q.writes))
        if not inputs or not outputs:
            raise ValueError(f"{operation} must declare inputs and outputs.")
        for term in inputs:
            if term != Q.Graph and (term, RDF.type, Q.State) not in graph:
                raise ValueError(f"{operation} has an invalid input: {term}")
        for term in outputs:
            if (term, RDF.type, Q.State) not in graph:
                raise ValueError(f"{operation} has an invalid output: {term}")
        successor = graph.value(operation, Q.next)
        if not outputs & set(graph.objects(successor, Q.reads)):
            raise ValueError(f"{operation} must supply an output read by {successor}.")

    # Distinct artifacts make the candidate/assessment/final handoffs explicit.
    handoffs = [(Q.Act, Q.Consequence, Q.Compare),
                (Q.Compare, Q.Assessment, Q.Revise),
                (Q.Revise, Q.Contribution, Q.Yield),
                (Q.Yield, Q.Continuation, Q.Orient)]
    for producer, result, consumer in handoffs:
        if ((producer, Q.writes, result) not in graph
                or (consumer, Q.reads, result) not in graph):
            raise ValueError(f"Missing result handoff: {producer} -> {result} -> {consumer}")

    prompt = (root / "bootstrap.txt").read_text(encoding="utf-8").strip()
    readme = (root / "README.md").read_text(encoding="utf-8")
    blocks = re.findall(r"^```text[ \t]*\n(.*?)^```[ \t]*$", readme,
                        flags=re.MULTILINE | re.DOTALL)
    if not prompt or prompt not in [block.strip() for block in blocks]:
        raise ValueError("README text block does not match bootstrap.txt.")
    return len(graph)


def main() -> int:
    try:
        count = validate(Path(__file__).resolve().parent)
    except (OSError, ValueError) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        return 1
    print(f"Valid: {count} triples; local definitions, connectivity, ordered path, handoffs, procedures, checkpoints, "
          "and bootstrap text checked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
