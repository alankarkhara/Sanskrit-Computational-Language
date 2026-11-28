# Reproduction and CLI usage

Requires Python 3.11+ (tested on the runtime stated in the release report). Install the declared dependency with `python -m pip install -r requirements.txt`, then extract ZIP, open release root, and run:

```sh
python -m unittest discover -s tests -q
python core080_cli.py core080/examples/semantic_core_080.scl
python native085_cli.py core080/examples/native_agents_085.scl > /tmp/scl_agents.json
python native085_cli.py core080/examples/native_agents_085.scl --verify /tmp/scl_agents.json
python publication/release_gate.py
```

`python scl.py examples/namaste.scl` runs a legacy example. The strict core `core080_cli.py` and the legacy `scl.py` are *different* entrypoints; forcing legacy linguistic constructs into the strict core is not an expected compatibility guarantee.

No native SCL networked agents, general recursion, mutable objects or formal machine-checked preservation is implied by these commands.
