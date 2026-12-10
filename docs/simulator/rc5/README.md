# RC5 Instruction Lab (review only)

The browser downloads a reproducible slice of the public SCL RC5 source at
`9a10bd0844e95ae1fa00c59686cae86beea49b69` (Zenodo DOI
[10.5281/zenodo.25031371](https://doi.org/10.5281/zenodo.25031371)).
The adapter calls RC5’s E4.46 and integrated review APIs. It does not execute
workflows, send typed text to a model or server, or create real authorizations.
The bundled fictional registry is explicit and is not the RC4 registry.
An ephemeral key created in the worker authenticates only its own clarification
history. Editing the request or context resets the dialogue.

Rebuild from the repository root (ensure the RC5 tag is fetched):

```sh
python -m pip install tzdata==2026.6
python website_tools/build_rc5_lab_engine.py --check
(cd docs/simulator/rc5 && sha256sum --check SHA256SUMS)
python -m http.server --directory docs 8000
```

The static UI can then be opened at `http://localhost:8000/simulator/rc5/`.
Run the native adapter tests with
`PYTHONTZPATH='' python -m unittest discover -s website_tools -p test_rc5_lab_bridge.py`.
The browser reuses the site’s already vendored [Pyodide 0.27.7 runtime](../lab/vendor/README.md)
(Python 3.12 and its bundled cryptography wheel, not the desktop CI dependencies).
The added [sqlite3 wheel](https://cdn.jsdelivr.net/pyodide/v0.27.7/full/sqlite3-1.0.0-cp312-cp312-pyodide_2024_0_wasm32.whl)
matches that version’s upstream Pyodide lock hash. It contains CPython’s sqlite3
module (the [bundled CPython license](../lab/vendor/pyodide/LICENSE-CPYTHON))
and [public-domain SQLite](https://sqlite.org/copyright.html), and is loaded for
imports only. The package preserves the pinned tzdata notices. No external corpus
or private laboratory records are bundled.

Test on a phone-width viewport as well as desktop: check both deadline branches;
answer a version question; edit the text to invalidate earlier answers; leave a
date without zone and then supply one. Verify a timestamped status inquiry asks
rather than acts, and that hybrid and fallback responses retain the original
text. Compare the machine output with the native adapter on the same context.
