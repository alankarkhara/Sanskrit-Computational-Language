# RC6 development verification and reproduction

## Local Python
From project root, use Python with vidyut==0.4.0 and the pinned RC5 requirements:

    export PYTHONPATH=. PYTHONTZPATH=''
    python -m unittest discover -s rc5 -p 'test*.py'
    python -m unittest discover -s rc6 -p 'test*.py'
    python -m unittest discover -s tests -p 'test*.py'
    python -m unittest rc6.test_cert33

Native-dependent tests skip unless SCL_NATIVE_BINARY points to an executable. Archive restore does not preserve all executable permission bits; verify the archived hash, then set the runner executable on Unix.
For the native source build, use cargo build --locked -p scl-cert-runner --bins from rc6-native. Do not silently fall back to a different toolchain or binary.

## Source fixture closure
The cumulative research archive supplies the pinned upstream test fixture source, prior bridge inventory and ledger. Translation inputs are separate from output and generated directly from source fixture tokens. Run bridge_translate33 with --include-ignored to generate the forced diagnostic stratum; accent_translate33 inventories explicitly accent-enabled method calls. Combine the two output arrays with no duplicate (file,line,function,helper) keys. Run native_audit33 with the native binary, combined rows, CERT32 ledger and output directory. Use --fresh-build-commit only when building from the specified Git checkout; archived replays omit it. Each input is executed twice in fresh runner processes. Preserve raw outputs and history, variant counts and source revision. Inspect nonexact and forced rows independently.
The development CI step is designed to repeat incremental verification against its own native build and upload outputs. A successful CI job is not itself proof of new coverage; inspect the emitted summary, witness JSON and ledger. The combined raw replay is a separate metric from the earlier filtered bridge. No new ID is credited from a test label or source-code presence.

## Remaining gap index
gap_index33 joins the remaining rule IDs to exact quoted source literals and fixture label locations; categories are prioritization hints, not support claims. The lexical scan can miss dynamically assigned IDs and can find strings in comments and documentation. A remaining candidate needs source-backed specification, a valid input, positive and negative native evidence, exception and interaction tests, review of precedence, and independent normative adjudication. Code-source locations in the index are paths relative to the archived vidyut-prakriya/src directory.

## Publication
Only development/rc6-cert23 is updated. Verify the RC5 immutable release separately, preserve ancestor commits, and do not tag RC6 until the agreed scientific and regression gates are met. Preserve upstream MIT notices, corpus attributions and source revision; source licensing review is still open. No real workplace accuracy claim from developer-designed cases. Original 40 and 1000-point comparative validation are separate release gates.
