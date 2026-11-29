# Study 2b merge notes (for the release merge)

Points to settle when Study 2b enters the release. They are not fixed on branch study2b, because run_study2.py, study2_providers.py and study2_config.py must stay byte-identical to tag v1.1.0-s2b2, the tag of the pilot (PI decision at Checkpoint B1, third issue; protocol 1.2 Section 3.6).

1. **Pause text at the last rung of the output-limit ladder.** When a Study 2b pilot call uses more than half of the limit, run_study2.py pauses with the message "... Pass stopped (protocol 3.4): double the limit and repeat the pass under a new run id." At the last rung (16384) there is no larger limit, so the instruction to double is wrong there. Observed in the pilot of google/gemini-4-carbon, arm High, run `run-20261128-s2b2-google--gemini-4-carbon-high-L16384`. The decision itself was unaffected, because tools/s2b_pilot_summary.py applies the rule and reports "limit rule not met at 16384". Fix at merge: at the last rung, say that the limit rule is not met and the replacement rule of protocol 3.4 applies.
2. **Help text of `--output-limit`.** run_study2.py describes the flag as "Study 2b only: output limit in tokens (pilot ladder 2048, 4096, 8192; research: the frozen limit)". The ladder of protocol 1.1 and 1.2 is 2048, 4096, 8192, 16384 (study2_config.STUDY2B_OUTPUT_LIMITS, which the runner enforces). Fix at merge: list 16384, or print the ladder from the configuration.

Neither point changes a request, a record, a check or a result.
