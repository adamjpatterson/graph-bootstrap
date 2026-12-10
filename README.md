# Graph Bootstrap: A Self-Referential Process

Graph Bootstrap uses an RDF graph in Turtle format to guide an LLM through an inquiry. It defines procedures for choosing a direction, acting, considering consequences, and revising the inquiry.

The graph acts as an algorithm that the model interprets and carries out, using relationships and procedures to guide the inquiry.

## Use the graph

Make [graph.ttl](graph.ttl) available to your model in a conversation with a concrete question or ongoing investigation. Then enter the [bootstrap prompt](bootstrap.txt):

```text
Read graph.ttl in full. Enter at q:Bootstrap and apply the loop to our
current investigation. Carry out one concrete contribution, then leave
the working state ready to resume.
```

The graph asks the model to make one concrete contribution, then summarize where the inquiry stands so it can continue. On every subsequent turn, the model resumes at `q:Orient` and applies the loop to the new input and retained state until you pause or end the process. No repeated bootstrap is needed. This includes standalone questions and changes of topic. Each response includes a brief cycle record of the task, action, result, state revision, and position in the loop.

## Explore the process

After bootstrapping, try these prompts:

```text
What node are you at?
```

Asks the model to identify its current position in the process. After a completed contribution, it may identify `q:Yield`.

```text
Trace the last contribution through the graph.
```

Asks the model to describe what happened and what changed at each operation, including any skipped transitions.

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
    Yield -->|Resume on every subsequent turn| Orient
    Yield -->|Change direction| Reframe
    Reframe --> Orient
    Yield -->|When warranted| Stop
```

The **working state** includes the purpose, current direction, basis for choosing the
next step, competing direction, evidence, and continuation. The model can reconsider
its own approach, including how it is applying the graph. The process allows the
model and user to revise their approach while keeping track of the question they
are pursuing.

## What we are exploring

Can a self-referential process help a model maintain and revise a direction of
inquiry across a collaboration?

This prototype combines relational structure with explicit procedural instructions.
**Any observed effect could come from either or their combination.** How consistently
a model follows the algorithm over an extended conversation remains an open question.

## Files

| File                                                 | Purpose                                                          |
| ---------------------------------------------------- | ---------------------------------------------------------------- |
| [graph.ttl](graph.ttl)                               | The original operational graph                                   |
| [bootstrap.txt](bootstrap.txt)                       | The bootstrap prompt                                             |
| [AGENTS.md](AGENTS.md)                               | Minimal file-loading guidance                                    |
| [MAINTENANCE.md](MAINTENANCE.md)                     | Repository maintenance guidance; load explicitly for maintenance |
| [validate.py](validate.py)                           | Structural and bootstrap consistency checks                      |
| [requirements.txt](requirements.txt)                 | Validation dependency                                            |
| [knowledge-graph-view.svg](knowledge-graph-view.svg) | Exported view of the graph                                       |

## Validation

For maintenance, use Python 3.10 or later:

```console
python -m pip install -r requirements.txt
python validate.py
```

The script checks Turtle syntax, local term definitions, connectivity including
predicate terms, operation targets, and agreement between the bootstrap prompt
and its README example.

## License

[MIT](LICENSE).
