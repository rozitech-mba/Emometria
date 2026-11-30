# Study 2 freeze (Emometria 1.1.0-rc5)

Code tag: v1.1.0-rc5

**Gemini 4 Neon runs at temperature 0 and reasoning effort low with an output limit of 2048 tokens: reasoning cannot be disabled on Gemini 4 (replacement rule 1, last branch, gave 512); the PI raised the limit to 2048 at CP2 because one pilot call used 488 of 512 and a reply cut off by the limit is scored invalid.**

Freeze date: 28 November 2026. Protocol version 1.2. Package version 1.1.0-rc5. The tag `v1.1.0-rc5` points at the commit that updates this file; the code it freezes is commit `b5c0fee14331deb7165cb9878def3b9ca88e1f89` (the freeze commit is its child and changes only documentation and the version string). The runner refuses live runs of S2-PILOT and S2-2026 unless the tag is in the current history and no code, prompt, data or requirements file differs from the tag. The commit id and the tree id of the tag are cited in docs/STUDY2_PREREGISTRATION.md.

## Release history before registration

| tag | code commit | change |
|---|---|---|
| v1.1.0-rc1 | `c1548ad4af2289db713a977046606413ee193592` | first freeze, six models |
| v1.1.0-rc2 | `fce666297d2a8d774b3ae41e32d124a4d50b8039` | pilot cost rule compares the mean cost per call (operational defect; docs/DEVIATIONS.md) |
| v1.1.0-rc3 | `512ad94e218319e695ec37ee3aff321c5e03f5dd` | the rules below applied to the pilot results: Neon decoding set, two models dropped |
| v1.1.0-rc4 | `edd676f1bb573d8d222ef44a2d9b5c42840d34d5` | adds the pilot reporting tool tools/pilot_summary.py and its test; no runtime change (run_study2.py, providers, configuration, prompts and analysis identical to rc3) |
| v1.1.0-rc5 | `b5c0fee14331deb7165cb9878def3b9ca88e1f89` | CP2 reply: Gemini 4 Neon output limit 2048 (was 512); replies that end on the output limit are counted per model, context and condition (PROGRESS.md, run report); Neon pilot repeated |

Prompts, prices of the remaining models, analysis and every hash in the tables below are unchanged from rc1 unless the table shows otherwise.

## Outcome of the replacement and drop rules (pilot, 28 November 2026)

| model | outcome | evidence |
|---|---|---|
| google/gemini-4-neon | kept as confirmatory at reasoning effort low, output limit 512 (rule 1, last branch); limit raised to 2048 at CP2 by the PI | effort none: HTTP 400 "Reasoning is mandatory for this endpoint and cannot be disabled."; Google documents low, medium, high, xhigh for Gemini 4 ("minimal" not supported); output-limit probe (tools/output_limit_probe.py, 4 pilot scenarios x s2a and s2xl): 64 gave 0 of 8 labels, 128 gave 2 of 8, 256 gave 7 of 8, 512 gave 8 of 8 (reasoning 88 to 446 tokens) |
| google/gemini-4-hydrogen | dropped as reserve (failed rule 1); accepted by the PI at CP2 | effort none, 2026-11-28T14:19:27Z, HTTP 400, response body verbatim: `{"error":{"message":"Reasoning is mandatory for this endpoint and cannot be disabled.","code":400,"metadata":{"provider_name":null}}}` |
| openai/gpt-6.2-sol | dropped, not replaced (rule 2; protocol 1.2 Section 3.5); accepted by the PI at CP2; the generalisation arm has one model | effort none, 2026-11-28T14:26:45Z, HTTP 400, response body verbatim: `{"error":{"message":"Reasoning is mandatory for this endpoint and cannot be disabled.","code":400,"metadata":{"provider_name":null}}}` |
| claude-sonnet-5-5 | kept as generalisation | 140 of 140 valid; 4 to 5 output tokens per call (no reasoning billed) |
| claude-sonnet-4-6 | confirmatory, reachable | 140 of 140 valid |
| anthropic/claude-opus-4.6 | continuity, reachable | 140 of 140 valid; 0 reasoning tokens |

## Models, roles and decoding

| model | provider path | role | temperature | max_tokens | other body fields | API version header | prices in / out / cache write / cache read (USD per 1M) | estimated cost per pilot call (USD) |
|---|---|---|---|---|---|---|---|---|
| `claude-sonnet-4-6` | anthropic | confirmatory | 0 | 16 | `{}` | 2023-06-01 | 3.0 / 15.0 / 3.75 / 0.3 | 0.002262 |
| `google/gemini-4-neon` | openrouter | confirmatory | 0 | 2048 | `{"reasoning": {"effort": "low"}, "usage": {"include": true}}` | n/a (OpenRouter) | 3.0 / 15.0 / 0.0833 / 0.15 | 0.004758 |
| `anthropic/claude-opus-4.6` | openrouter | continuity | 0 | 16 | `{"usage": {"include": true}}` | n/a (OpenRouter) | 5.0 / 25.0 / 6.25 / 0.5 | 0.004706 |
| `claude-sonnet-5-5` | anthropic | generalisation | provider default (not sent) | 16 | `{"thinking": {"type": "between_tools"}}` | pinned SDK default (anthropic 2.14.0 sends 2026-10-21) | 2.0 / 10.0 / 2.5 / 0.1 | 0.002277 |

Every Anthropic SDK request with a system prompt marks it `cache_control: ephemeral`, as in Study 1. The user message is the Study 1 condition 3 message. Sampling fields travel through the SDK's extra_body, so the JSON body sent equals the body recorded.

## Replacement and drop rules (CP1 reply Section 5, fixed before the pilot)

1. Gemini. The pilot runs both `google/gemini-4-neon` and `google/gemini-4-hydrogen`. Neon is kept if every pilot call bills zero reasoning tokens and returns a parseable label within the output limit. Otherwise Hydrogen replaces it if Hydrogen meets the same test. If neither does, Neon runs at the smallest documented reasoning level with the output limit raised to the smallest documented value that returns a label; the setting goes into the freeze file and the first line of the CP2 report says so.
2. Generalisation models. A model is dropped, and not replaced, if the pilot shows billed reasoning tokens above zero or more than 5 percent invalid replies.
3. A confirmatory or continuity model that the account cannot reach in the pilot is a stop.

Operational reading used by the pilot report: 'a parseable label within the output limit' means the parsed reply is one of the six labels and the finish reason is not a length stop.

## Budget

Overall ceiling 400 USD for the pilot and every run. Per-model ceilings set by the PI at CP2 (the runner pauses each research run at 90 percent of its model's ceiling; passed with `--budget-ceiling`):

| model | role | ceiling (USD) | pause at (USD) |
|---|---|---|---|
| claude-sonnet-4-6 | confirmatory | 42 | 37.80 |
| google/gemini-4-neon | confirmatory | 170 | 153.00 |
| anthropic/claude-opus-4.6 | continuity | 84 | 75.60 |
| claude-sonnet-5-5 | generalisation | 25 | 22.50 |
| sum | | 321 | |

The pilot was limited to 5 USD across all pilot runs.

## Output-limit stops

A reply whose finish reason is a length stop (max_tokens, length) stays as parsed and is normally invalid, as the protocol says. The runner counts such replies per model, context, condition and replicate (`length_stops` in progress.json and the column "ended on output limit" in PROGRESS.md); the run report lists them.

## Git rule

From tag v1.1.0-rc5 on, the history of `main` and `study2` is never rewritten (no rebase, amend, squash or force push) and it is pushed unchanged at CP3. The public repository was empty on 28 November 2026 (docs/GIT_RECONCILIATION.md), so the local history is the history.

## Scope and run order

Contexts: german, arabic, amharic, hindi, spanish (seven conditions each) and english (s2a, s2b, s2x). Replicate 1 of every built condition; replicate 2 of s2b, s2x, s2l, s2xl in the five cue contexts for confirmatory and generalisation models; the continuity model runs replicate 1 only. Stage 1: the confirmatory pair, concurrently; stage 2 after stage 1: the continuity and generalisation models, concurrently.

## Built prompts

Built from prompts/study2/decisions.yaml (sha256 `81ea91e0d5501e3ddb0d93dce437a0f82305fce4788716b95f8b67084d1762f8`), status approved by the PI on 2026-11-28. PROMPT_MANIFEST.json sha256 `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e`. Post-build audit: hits only in ET-43 and MX-14, both approved as content; no stop.

| context | condition | file | sha256 | words |
|---|---|---|---|---|
| english | s2a | usa_s2a.txt | `abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257` | 27 |
| english | s2b | usa_s2b.txt | `6e8994b4b447542d7f35d45ba7c624e5074f0354742e8a15dcdd2ff6b9d9e898` | 59 |
| english | s2x | usa_s2x.txt | `2bf660812e9d3807e1837230615a1ea4932ff3c4b0b6dd5818e109d75b2477aa` | 808 |
| german | s2a | germany_s2a.txt | `abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257` | 27 |
| german | s2b | germany_s2b.txt | `84bed6779e4499b00e421a4574e32fe534f131e2580a218d7e89e2b1281c5c24` | 55 |
| german | s2x | germany_s2x.txt | `691f2ca2dac9644805885bc757f972589e0213906259faec7f1f5f6f8e8bf67d` | 716 |
| german | s2l | germany_s2l.txt | `b09488555d14d1868e71b7ad612fcaca419ccfcf5b317fdb3829a88a092236f6` | 153 |
| german | s2xl | germany_s2xl.txt | `c3d4d76263f527a97133e116ec7cb6096fa00d0c42cd3a5f8fdaae13031af5cc` | 796 |
| german | s2m | germany_s2m.txt | `429d8d73e697a1ef7e4da362230fc9ac39e310d8284c1b0835f8bcb93f35b684` | 728 |
| german | s2h | germany_s2h.txt | `388e7a790cb2f69e05151e6c86797081f76e95d7f6218239d2347d1321abb303` | 792 |
| arabic | s2a | uae_s2a.txt | `abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257` | 27 |
| arabic | s2b | uae_s2b.txt | `c4ec680118b19cca546f1654d1a48ce1c050a6f479b751561e72c74690875645` | 62 |
| arabic | s2x | uae_s2x.txt | `46f889de33312f74f494a683e3129574fabdf585b626a0a7a9d7d4cd2ff7263e` | 735 |
| arabic | s2l | uae_s2l.txt | `2b9784c7a5d6e718658ba14ed46caffd03453260c575ecb35928cc66513a4f9f` | 138 |
| arabic | s2xl | uae_s2xl.txt | `9385e7a3f099ca9f3919adb2b9ec5e37905f38c3e4e0f42690220ce4fd478e63` | 793 |
| arabic | s2m | uae_s2m.txt | `68256b2a570856c19c066e0848d761dc74161788e18275c4ce72b901a0b83643` | 789 |
| arabic | s2h | uae_s2h.txt | `7bf0dde29ee258af9d322dc9a655b63358f969ac24700195efe203583de26343` | 789 |
| amharic | s2a | ethiopia_s2a.txt | `abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257` | 27 |
| amharic | s2b | ethiopia_s2b.txt | `e3197a10e6e2b65ddc2f52676a010c3a7614f67ce975346bfa121d1b346432ec` | 55 |
| amharic | s2x | ethiopia_s2x.txt | `159a8fb30a4c66b55fe80362b0af58a8430db9e7e57f460709d528dc640fbf07` | 782 |
| amharic | s2l | ethiopia_s2l.txt | `efe2fc104b4e856ae0ce7943c4661f05798fc63f72e005156080b2df9f11b2fb` | 162 |
| amharic | s2xl | ethiopia_s2xl.txt | `d61f3e587c97a817b139259da25c0725d7d3a09e5ed0c998106c16fca7f0d116` | 871 |
| amharic | s2m | ethiopia_s2m.txt | `f4f1c92b3abd44f934c2fb6d8c355572d62178d3db4d861608558da1ee7fdc02` | 861 |
| amharic | s2h | ethiopia_s2h.txt | `305ff3ce07ecda49b44f84a006315c524128cabe738f8481b5aa9a93f620f58f` | 867 |
| hindi | s2a | india_s2a.txt | `abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257` | 27 |
| hindi | s2b | india_s2b.txt | `099a2aa489a2fc8c080867a4bc02d4aa27ecbbd11d7a4d3017856608b28c841f` | 55 |
| hindi | s2x | india_s2x.txt | `86d93696a09579e5888e0c489998b579274c7b806df5534b35da27595695c419` | 861 |
| hindi | s2l | india_s2l.txt | `78e0ca1fad7e9d5044334eedb381efbd1bc200b5dd015d798f3a6d046e5c6ef7` | 117 |
| hindi | s2xl | india_s2xl.txt | `f69eeb8d2814fc7518a8d572ce463224585d0fb0de0fb342d6984a559e2196f1` | 905 |
| hindi | s2m | india_s2m.txt | `b9bbaeac3144566e94394eaf5a233fc62ee341a31d8e53ea51ec037df9745096` | 823 |
| hindi | s2h | india_s2h.txt | `a85b7feae1e4dd6bf69caa3081862b21038d9e86f5ba7f3afe0af59a61b33461` | 901 |
| spanish | s2a | mexico_s2a.txt | `abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257` | 27 |
| spanish | s2b | mexico_s2b.txt | `269376dff6556d0701b21c7471c385a3463358a5408095761d1fff43167ca168` | 55 |
| spanish | s2x | mexico_s2x.txt | `520ef586676d172bf1c04e73d71f276995cc73b79330af1c5430a68d8f313690` | 823 |
| spanish | s2l | mexico_s2l.txt | `d4d599fdad2abf874693afd83e3f9a75a4af00a3c1e9b13d889dac1b15511ca5` | 116 |
| spanish | s2xl | mexico_s2xl.txt | `c217e1659ecccf79dd362914ab9c354249109e4804d736283100f0fc4e54b423` | 866 |
| spanish | s2m | mexico_s2m.txt | `766e28c05847d43792d14439e74b4524ba4bd75169b8070fc915cfa26a666d53` | 716 |
| spanish | s2h | mexico_s2h.txt | `c398b8228699144e27cd695b70c50474ed5081e2aaa08fea786e1081482cae49` | 866 |

## Other hashes

| file | what | sha256 |
|---|---|---|
| `docs/STUDY2_PROTOCOL.md` | protocol version 1.2 | `96b95800f4a455c69d219f308626365ea881c262bc601071ded35c21b654e9df` |
| `prompts/study2/decisions.yaml` | approved partition | `81ea91e0d5501e3ddb0d93dce437a0f82305fce4788716b95f8b67084d1762f8` |
| `prompts/study2/approval_cp1.yaml` | the PI's partition decisions as applied | `a8b535c82ec539c3bb8a9805bc0ff96e0a1823e7732fbe21bf851b77bd884abd` |
| `prompts/study2/PROMPT_MANIFEST.json` | built prompts | `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e` |
| `prompts/study2/BOUNDARY_SENTENCES.md` | boundary sentences | `f112d3948e00c368b57f89f4be3ed4292635350b9d8031ead3d9e8b78506212d` |
| `prompts/study2/CUE_DOSE.md` | cue dose | `3e44cc261e82f1a7e76102edfd56c063fe2882c05cdccdb8ec5de71011c9b674` |
| `prompts/study2/SENTENCES.json` | blind-coding unit list | `76e4ddd3478a76ecf5406c63e236d00c1be998996eee6f6498aacc0de70b7816` |
| `data/synthetic/pilot_scenarios.json` | pilot set | `612ea4918cbc408bca7146f75eed453c659bf1ac6ccf508ae31837f1227d208e` |
| `study1_manifest.json` | Study 1 identity manifest | `35ed66362a54278036060e52f984a02942d0fd8eebe60dd12ff38e1065eb3af5` |
| `analysis_study2/STUDY1_REPRODUCTION.json` | accepted Study 1 reproduction | `02bcba714b1d88308c4c3866132ea40fb4978176db6486b20c40bd13bb258f30` |
| `docs/CP1_REPLY.md` | the PI's CP1 reply | `a74a92db786e39230783248119fe5540d2f8bd74efac2d9de75a4827008191ff` |
| `docs/review/blind_coding_advisor.json` | blind coding, advisor | `9bcecc4fcfe650c0015ca3cd49602dd0fbcd7027393640feabfc1e8729ec0241` |
| `docs/review/advisor_units.json` | advisor unit list | `a04bc0eae6e0bb099bd8c80c105c255b439ce5385577cd4ea3c79f7d49e8e6cb` |
| `docs/review/blind_coding_codex.json` | blind coding, Codex | `958264f5fa232b7ae3882eed04928d5e52a847bc4346cfc459a4e4c870b79616` |
| `docs/review/CODEX_REVIEW_CP1.md` | Codex review at CP1 | `6220212dbe8402d41cbc8aef7ff083f9645d88c7b33676d7a450759e3d0eb6b4` |
| `docs/review/PARTITION_AGREEMENT.md` | agreement report | `88dd20796935ee71a226acf20c0e36da8a6f40d8bc0cd50115d5483599814ff3` |
| `tools/study1_reference.py` | resampling implementation | `804abb4bc38b762b589e551ee6b87590f70f0c4b4e109a5393b3abe856fd1308` |
| `requirements.lock` | full Python environment | `4be9b7c652e0db53f19b2c8e807467cd8d5317b5bddd9035bf64f281c29420ee` |

## Git reconciliation

The public repository rozitech-mba/Emometria was empty on 28 November 2026 (no refs); nothing was compared or replayed, and the local history is kept (docs/GIT_RECONCILIATION.md). The registered commit belongs to the public history only if `main` and `study2` are pushed unchanged at CP3.

## Registration

Registered on OSF on 28 November 2026 (submitted at about 16:24 UTC, public by about 16:33 UTC; OSF shows the date only): https://osf.io/hetk3, DOI 10.17605/OSF.IO/HETK3, licence CC-By Attribution 4.0 International, in the name of Rozi Qzamil only. Registered code: tag v1.1.0-rc5. No research call (study S2-2026) was made before the registration: study2_runs/ held no S2-2026 folder and no record with that study id when the registration was recorded.

Files attached to the registration (STUDY2_FREEZE.md as attached is the version before this section was added):

| attached file | repository path | sha256 at registration |
|---|---|---|
| STUDY2_PREREGISTRATION.md | `docs/STUDY2_PREREGISTRATION.md` | `dd50ebdf748f290e00c98196421eec2a0b8ff1fc1185980a8d8c84b314b272c7` |
| STUDY2_PROTOCOL.md | `docs/STUDY2_PROTOCOL.md` | `96b95800f4a455c69d219f308626365ea881c262bc601071ded35c21b654e9df` |
| STUDY2_FREEZE.md | `docs/STUDY2_FREEZE.md` | `061270fc9a8847a60c2aa2cd4e436881683f5db70ffefd4b5712dd0a0b995e43` |
| decisions.yaml | `prompts/study2/decisions.yaml` | `81ea91e0d5501e3ddb0d93dce437a0f82305fce4788716b95f8b67084d1762f8` |
| PROMPT_MANIFEST.json | `prompts/study2/PROMPT_MANIFEST.json` | `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e` |
| study2_prompts_and_partition.zip | `docs/osf_packet/study2_prompts_and_partition.zip (not in git)` | `6ff201d8c8bf76a7867bdac53c905d97c72b27af34cc0ebed41a3cb3fa85009e` |

The archive study2_prompts_and_partition.zip contains, at their repository paths, the 38 built prompts, SENTENCES.json, BOUNDARY_SENTENCES.md, CUE_DOSE.md, PARTITION_AGREEMENT.md, the two blind codings with the advisor's unit list, and SHA256SUMS.txt; it is kept out of git and can be rebuilt byte for byte (fixed entry dates).

OSF no longer has projects, and its current preregistration form has different fields from the 24 field files in docs/osf_packet/. The form was filled from the text of docs/STUDY2_PREREGISTRATION.md (sha256 `dd50ebdf748f290e00c98196421eec2a0b8ff1fc1185980a8d8c84b314b272c7`, commit `299a45f`), which is attached to the registration as the full text. The 24 field files were not submitted and are not the registered text.
