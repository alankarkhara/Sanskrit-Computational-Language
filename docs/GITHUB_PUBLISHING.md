# Publishing SCL v1.0.0-rc.1 on GitHub

1. Verify all rights, patent implications, dependencies and third-party notices before making the repository public; the Apache-2.0 choice alone cannot resolve these.
2. Create a repository (preferably private until that review completes) and upload **the contents** of the `SCL_v1_0_RC` directory, not the enclosing folder.
3. Confirm GitHub recognizes `README.md` and `LICENSE` as Apache-2.0. The previous README is at `docs/archive/README_pre_v1_release.md`.
4. Install dependencies with `python -m pip install -r requirements.txt`, then run `python -m unittest discover -s tests -q`, `python -W error::ResourceWarning -m unittest discover -s tests -q`, and `python publication/release_gate.py` from repository root.
5. Tag `v1.0.0-rc.1` (GitHub release title: **SCL v1.0 Release Candidate 1**), enable **Set as a pre-release**, and do not select **Set as latest release**.
6. Use `docs/RELEASE_NOTES_v1.0-rc1.md` as the release-note basis; acknowledge real two-local-LLM tests, independent audits and production security are not complete.
7. GitHub publication and git push have **not** been performed by this package preparation.
