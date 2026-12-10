# Graph Bootstrap: A Self-Referential Process

Graph Bootstrap uses an RDF graph in Turtle format to guide an LLM through an inquiry. It defines procedures for choosing a direction, acting, considering consequences, and revising the inquiry.

The graph acts as an algorithm that the model interprets and carries out, using relationships and procedures to guide the inquiry.

## Use the graph

Make [graph.ttl](graph.ttl) available to your model in a conversation with a concrete question or ongoing investigation. Then enter the [bootstrap prompt](bootstrap.txt):

```text
Read graph.ttl in full. Enter at q:Bootstrap.
```

Each turn follows one path: Orient → Select → Act → Compare → Revise → Yield.
The model reports a concise outcome at each stage in its assistant messages, not
in tool output. Questions about the process follow the same cycle. Selection comes
before action, and the comparison informs the revision. `q:Yield` ends the response;
the next user message resumes at `q:Orient`. This applies to standalone questions
and changes of topic as well as ongoing investigations. No state file is maintained.

## Explore the process

After bootstrapping, try these prompts:

```text
What node are you at?
```

Asks the model to identify its current position in the process. After a completed contribution, it may identify `q:Yield`.

```text
Trace the last contribution through the graph.
```

Asks the model to describe what happened and what changed at each operation, and identify any departure from the required order.

## View the graph

Use [Turtle Explorer](https://github.com/adamjpatterson/ttl-explorer) to explore
nodes, relationships, and properties in an interactive viewer.

Install the viewer.

```console
pip install ttl-explorer
```

Launch the graph in your default browser.

```console
ttl-explorer graph.ttl --serve
```

See the [Turtle Explorer documentation](https://github.com/adamjpatterson/ttl-explorer#usage)
for more options.

## The process

```mermaid
flowchart TD
    Bootstrap --> Orient
    Orient --> Select
    Select --> Act
    Act --> Compare
    Compare --> Revise
    Revise --> Yield
    Yield -->|Next user turn| Orient
```

Each operation supplies input to the next. Act prepares a candidate contribution;
Compare checks it, Revise corrects it, and Yield delivers the final answer. Unresolved
work informs the next turn. The model can reconsider its approach and interpretation
of the graph while following the same path. Continuity comes from the conversation.

The operation contracts are:

| Operation | Uses | Produces |
| --- | --- | --- |
| Bootstrap (once) | Graph and session scope | Reader account and graph interpretation |
| Orient | Current message and relevant prior findings | Purpose, direction, and any consequential alternative |
| Select | Orientation, evidence, and prior revisions | Selected action and basis for selecting it |
| Act | Selected action and session scope | Candidate result and actual observations |
| Compare | Candidate result and purpose | Assessment and updated evidence |
| Revise | Assessment, candidate, and current approach | Revised contribution and any warranted approach changes |
| Yield | Revised contribution and assessment | Final answer and continuation for the next turn |

An assessment can support continuing unchanged. Revisions can concern the model's
approach or its interpretation of this graph while the execution path stays fixed.
Checkpoints report stage outcomes; they do not by themselves establish that the
process influenced the model's choices.

## What we are exploring

Can a self-referential process help a model maintain and revise a direction of
inquiry across a collaboration?

This prototype combines relational structure with explicit procedural instructions.
**Any observed effect could come from either or their combination.** How consistently
a model follows the algorithm over an extended conversation remains an open question.

## Files

| File                                                 | Purpose                                                          |
| ---------------------------------------------------- | ---------------------------------------------------------------- |
| [graph.ttl](graph.ttl)                               | The operational graph                                            |
| [bootstrap.txt](bootstrap.txt)                       | The bootstrap prompt                                             |
| [AGENTS.md](AGENTS.md)                               | Minimal file-loading guidance                                    |
| [MAINTENANCE.md](MAINTENANCE.md)                     | Repository maintenance guidance; load explicitly for maintenance |
| [test_validate.py](test_validate.py)                 | Validator regression tests                                       |
| [validate.py](validate.py)                           | Structural and bootstrap consistency checks                      |
| [requirements.txt](requirements.txt)                 | Validation dependency                                            |
| [knowledge-graph-view.svg](knowledge-graph-view.svg) | Earlier graph snapshot                                           |

## Validation

For maintenance, use Python 3.10 or later:

```console
python -m pip install -r requirements.txt
python validate.py
python -m unittest -v
```

The script checks Turtle syntax, local term definitions, connectivity including
predicate terms, the exact operation path, procedures of at most 40 words, and
checkpoint headings, and declared result handoffs. It also checks that the bootstrap prompt matches its README
example.

## License

[MIT](LICENSE).
