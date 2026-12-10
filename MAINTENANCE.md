# Repository maintenance

This repository publishes an experimental graph-encoded process for inquiry.
Read README.md before making changes. graph.ttl and bootstrap.txt are the payload;
this file is maintenance guidance, not part of that payload. Load this guidance
only when explicitly requested for repository maintenance.

Do not automatically bootstrap the graph merely because this repository is open.
Apply it when the user requests it.

Keep the graph and bootstrap prompt consistent with the README. Preserve the
original prototype in Git before revising it. Describe the graph’s procedures and
observed behavior accurately. Distinguish intended effects from observations.

After graph, bootstrap, or README edits, run `python validate.py` using an
environment with the dependencies in requirements.txt. Runtime use of the graph
does not require installing a Python package.
