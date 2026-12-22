# Guarded confirmation candidate, based on SCL RC5

Status: local research candidate. The released v1.0.0-rc.5 and the recorded advisory experiment are unchanged. The original released full-source prose facade already avoids calling an advisory model. The experiment used a different route: its runner put the SCL question into a model prompt and let the model answer.

## Application contract

`rc5.runtime.interpret_guarded_prose(packet, backend, session=...)` returns a review-only status. For a whole-source communication with competing meanings, `needs_confirmation` carries the current display question and structured options, and no definitive candidate or model completion. To confirm a recognized choice, the application obtains an explicit response from its authorized confirmation controller using the existing `confirm_prose` API. The caller applies the returned record with its trusted session, current history and head, and controller public identity. Never ask the advisory model to choose or manufacture that record. Present each remaining question if more than one field requires resolution. `confirmed_interpretation` is a meaning, not permission. When the input already has one candidate, `unique_interpretation` does not imply a sender confirmed it. Keep the current history head in trusted application state; an earlier state is not a valid substitute for the current state.

Hybrid and ordinary prose retain advisory support. Their model text stays in `advisory`, with `candidate=None` and `status=unverified_advisory`. A recognized local fragment is not proof of paragraph-wide interpretation. No path here authorizes or executes a task.

`rc5.e446_trial.guarded_trial` runs the guarded human-to-agent arm without changing the no-SCL comparator. The archival advisory trial remains reproducible. For new research intake, `python -m rc5.e446_lab cases.json output.jsonl --guarded` exposes the candidate path; that CLI does not simulate author confirmation. A real UI/API must call the native confirmation controller and pass the authenticated record back. This patch does not modify hosted interfaces or implement agent-to-agent handoff for the new trial.

## Validation scope

The controlled replay checks the new guarded entry point against the frozen 1,000 synthetic inputs and the earlier released-engine native-path audit. It checks pending state, both legitimate branches, expected candidate identity, the clear-control route and no model calls or side effects on those inputs. It does not establish how often an author responds, what an unrestricted parser would recognize, or effect on real-work tasks. Under matched information and clarification budgets, a future end-to-end study should compare against a conventional structured confirmation gate as well as an advisory/no-SCL baseline.
