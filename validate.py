"""Validate the repository graph and bootstrap text; run with Python 3.10+."""
from pathlib import Path
import re
import sys

from rdflib import Graph, Namespace, RDF, URIRef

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
    print(f"Valid: {count} triples; local definitions, connectivity, operation targets, "
          "and bootstrap text checked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
