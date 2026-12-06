# RC4 English acoustic prominence pilot

This RC4 module extracts evidence of possible emphasis from **local audio and a caller-supplied word-timed transcript**. It does not transcribe speech, align it automatically, verify that the supplied transcript matches the actual speech, recognize a speaker, or infer an action. It never produces a plan, grant, or exclusive restriction.

## Run

~~~sh
python -m core080.prosody_rc4 rc4_examples/prosody_actor.wav rc4_examples/prosody_actor.json
python -m core080.prosody_rc4 rc4_examples/prosody_object.wav rc4_examples/prosody_object.json
python -m core080.prosody_rc4 rc4_examples/prosody_ambiguous.wav rc4_examples/prosody_ambiguous.json
python -m core080.prosody_rc4 rc4_examples/prosody_neutral.wav rc4_examples/prosody_neutral.json
~~~

Input is a mono, 16-bit PCM WAV (8–48 kHz and at most 20 s) plus a JSON object with `language: "en"`, exact `text`, and ordered `words`. Each word record has integer, zero-based, half-open `start` and `end` text offsets and aligned `start_ms` and `end_ms`. The program validates complete token coverage, monotonic nonoverlapping word intervals, and audio bounds. It accepts up to 32 English alphanumeric tokens and limited straight punctuation, apostrophes and hyphens. See the example JSON for exact layout. Processing is offline; the report contains the transcript, not the audio bytes. Avoid committing private recordings, reports, or transcripts.

## Interpretation

- **contrast_candidate:** An aligned word has at least two positive cues and is sufficiently distinguished from close alternatives. The report gives source text and audio time spans, acoustic values, and the relative cues. For example a prominent “Maya” makes the actor a plausible contrast, not “only Maya.”
- **ambiguous:** Multiple or closely competing prominence hypotheses remain. Ask what the speaker meant.
- **abstain:** No robust multi-cue evidence. Silence, noise, or sparse usable voiced windows do not create a reading. The pilot does not infer emphasis from a transcript alone.

The host estimates pitch from short voiced windows via normalized autocorrelation, computes centered RMS loudness (dBFS), measures supplied aligned duration, and lightly adjusts duration by word length. It compares cues with medians within the same utterance. The local SCL rules `prosody_contrast_supported` and `prosody_implies_exclusive` implement the evidence/authority boundary, not Pāṇinian prosodic rules. The score and thresholds are engineering heuristics, **not calibrated probabilities**, and the returned accent span is not a semantic argument binding. This configuration must be assessed on separately annotated natural English recordings and should not be applied to Hindi or other languages without validation.

The actor and object fixture pairs have identical text (“Have Maya read the report.”) but purposely different synthetic pitch, energy and timing. They return `Maya` and `report`, respectively. The ambiguity and neutral fixtures exercise abstention. The WAVs contain periodic tones, not natural speech; they verify robustness of the implemented evidence path only. Audio SHA-256, alignment digest, and report digest support deterministic recomputation with `verify_report`; they are not signatures or speaker proofs.

The Python API `core080.discourse_surface_rc4.review_spoken(wav_bytes, alignment)` also attaches possible emphasis to the preserved text punctuation report. This combined report remains review-only, even if the unchanged transcript would otherwise be accepted as a workflow. Neither timestamps nor a prominent word supply a new grant or an exclusive restriction.
