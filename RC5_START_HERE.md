# Sanskrit Computational Language — RC5 E4.46-based staging candidate

Current release-facing documentation is [README.md](README.md), [RELEASE_RC5.md](RELEASE_RC5.md), and [the consolidated specification](docs/rc5/RC5_LANGUAGE_SPECIFICATION.md). The active runtime is `rc5.runtime`; see [API](docs/rc5/RC5_API.md), [architecture](docs/rc5/RC5_ARCHITECTURE.md), [rule accounting](docs/rc5/RC5_RULE_ACCOUNTING.md), [validation](docs/rc5/RC5_VALIDATION.md), and [publication checklist](docs/rc5/RC5_RELEASE_CHECKLIST.md).

```sh
python -m pip install -r requirements-rc5.txt
PYTHONTZPATH='' python -B tools/rc5_quickstart.py
PYTHONTZPATH='' python -B verify_rc5.py --output ../rc5-verification
```

Use Python 3.13.5 and pinned dependencies. All prior runtime profiles are retained. The current archive manifest is `RC5_RELEASE_MANIFEST.json`; historical E4.46 metadata and original RC4 checksum-listed root documents are retained under `docs/rc5/`. The original 404 RC5 and 1,366 RC4 unit tests and inherited 68-component gate were rerun on clean E4.46 during this cycle. No external model inference, independent scholarly validation or comparative token measurement was obtained. This staging candidate is not publicly released or independently scientifically certified. Full repository provenance and privacy clearance is still required for public distribution.
