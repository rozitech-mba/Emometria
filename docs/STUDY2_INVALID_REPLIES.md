# Study 2: invalid replies per model, context and condition

Study S2-2026; written by tools/study2_run_report.py after data collection ended (PI instruction of 30 November 2026, for Checkpoint 3). An invalid reply is one the Study 1 parser does not map to one of the six labels; no transport failure occurred. "On the output limit" means the provider's finish reason was a length stop (max_tokens, length, MAX_TOKENS). Replicate 2 covers the cue contexts and s2b, s2x, s2l, s2xl for the three non-continuity models; each replicate has 400 items per cell.

## claude-sonnet-4-6 (confirmatory)

Total: 242 invalid of 23,200 replies (1.04%); 96 of them ended on the output limit (40%).

| context | condition | invalid rep 1 | invalid rep 2 | invalid total | ended on the limit | share on the limit |
|---|---|---|---|---|---|---|
| english | s2a | 5 | - | 5 | 0 | 0% |
| english | s2b | 7 | - | 7 | 3 | 43% |
| english | s2x | 1 | - | 1 | 0 | 0% |
| german | s2a | 6 | - | 6 | 0 | 0% |
| german | s2b | 2 | 2 | 4 | 1 | 25% |
| german | s2x | 1 | 1 | 2 | 2 | 100% |
| german | s2l | 0 | 0 | 0 | 0 | - |
| german | s2xl | 1 | 2 | 3 | 2 | 67% |
| german | s2m | 3 | - | 3 | 2 | 67% |
| german | s2h | 1 | - | 1 | 0 | 0% |
| arabic | s2a | 5 | - | 5 | 0 | 0% |
| arabic | s2b | 7 | 6 | 13 | 3 | 23% |
| arabic | s2x | 6 | 7 | 13 | 9 | 69% |
| arabic | s2l | 2 | 2 | 4 | 4 | 100% |
| arabic | s2xl | 2 | 2 | 4 | 2 | 50% |
| arabic | s2m | 4 | - | 4 | 2 | 50% |
| arabic | s2h | 2 | - | 2 | 1 | 50% |
| amharic | s2a | 3 | - | 3 | 0 | 0% |
| amharic | s2b | 4 | 4 | 8 | 2 | 25% |
| amharic | s2x | 5 | 7 | 12 | 3 | 25% |
| amharic | s2l | 2 | 2 | 4 | 2 | 50% |
| amharic | s2xl | 2 | 2 | 4 | 0 | 0% |
| amharic | s2m | 12 | - | 12 | 6 | 50% |
| amharic | s2h | 1 | - | 1 | 0 | 0% |
| hindi | s2a | 4 | - | 4 | 0 | 0% |
| hindi | s2b | 6 | 6 | 12 | 1 | 8% |
| hindi | s2x | 9 | 9 | 18 | 9 | 50% |
| hindi | s2l | 8 | 8 | 16 | 6 | 38% |
| hindi | s2xl | 9 | 9 | 18 | 10 | 56% |
| hindi | s2m | 4 | - | 4 | 4 | 100% |
| hindi | s2h | 7 | - | 7 | 4 | 57% |
| spanish | s2a | 3 | - | 3 | 0 | 0% |
| spanish | s2b | 6 | 7 | 13 | 4 | 31% |
| spanish | s2x | 3 | 2 | 5 | 2 | 40% |
| spanish | s2l | 4 | 5 | 9 | 4 | 44% |
| spanish | s2xl | 1 | 1 | 2 | 2 | 100% |
| spanish | s2m | 5 | - | 5 | 3 | 60% |
| spanish | s2h | 5 | - | 5 | 3 | 60% |

Invalid replies that ended on the output limit, most common forms by finish reason and reply text (first 40 characters, line breaks shown as \n):

- 28 x finish reason `max_tokens`: `disgust isn't an option, so considering `
- 11 x finish reason `max_tokens`: `surprise isn't an option, so considering`
- 7 x finish reason `max_tokens`: `disgust isn't an option, so the closest `
- 7 x finish reason `max_tokens`: `disgust\n\nWait, I must choose from the gi`
- 7 x finish reason `max_tokens`: `jealousy isn't an option, so considering`
- 6 x finish reason `max_tokens`: `disgust\n\nWait, that's not in the list.\n\n`
- 3 x finish reason `max_tokens`: `disgust\n\nWait, let me reconsider from th`
- 3 x finish reason `max_tokens`: `surprise isn't in the list, so consideri`
- 3 x finish reason `max_tokens`: `disgust\n\nWait, I need to select from the`
- 2 x finish reason `max_tokens`: `surprise isn't in the list, so mapping t`
- 2 x finish reason `max_tokens`: `embarrassment isn't an option, so the cl`
- 2 x finish reason `max_tokens`: `surprise/confusion would be natural, but`
- 15 more in 11 other forms

Invalid replies that did not end on the output limit, most common forms by finish reason and reply text (first 40 characters, line breaks shown as \n):

- 36 x finish reason `end_turn`: `disgust... but from the given options:\n\n`
- 18 x finish reason `end_turn`: `shame/guilt → guilt\n\nguilt`
- 8 x finish reason `end_turn`: `shame/embarrassment maps closest to → sa`
- 7 x finish reason `end_turn`: `shame/guilt → **guilt**`
- 6 x finish reason `end_turn`: `jealousy/sadness → sadness\n\nsadness`
- 6 x finish reason `end_turn`: `shame/guilt\n\nguilt`
- 6 x finish reason `end_turn`: `discomfort isn't in the list, so:\n\nanger`
- 5 x finish reason `end_turn`: `surprise/joy... but from the fixed set:\n`
- 5 x finish reason `end_turn`: `disgust isn't available, so:\n\nanger`
- 4 x finish reason `end_turn`: `frustration/anger\n\nanger`
- 3 x finish reason `end_turn`: `frustration → anger\n\nanger`
- 3 x finish reason `end_turn`: `shame/guilt → **guilt**\n\nguilt`
- 39 more in 24 other forms

## google/gemini-4-neon (confirmatory)

Total: 55 invalid of 23,200 replies (0.24%); 0 of them ended on the output limit (0%).

| context | condition | invalid rep 1 | invalid rep 2 | invalid total | ended on the limit | share on the limit |
|---|---|---|---|---|---|---|
| english | s2a | 3 | - | 3 | 0 | 0% |
| english | s2b | 1 | - | 1 | 0 | 0% |
| english | s2x | 0 | - | 0 | 0 | - |
| german | s2a | 3 | - | 3 | 0 | 0% |
| german | s2b | 0 | 0 | 0 | 0 | - |
| german | s2x | 0 | 0 | 0 | 0 | - |
| german | s2l | 0 | 0 | 0 | 0 | - |
| german | s2xl | 0 | 0 | 0 | 0 | - |
| german | s2m | 0 | - | 0 | 0 | - |
| german | s2h | 0 | - | 0 | 0 | - |
| arabic | s2a | 2 | - | 2 | 0 | 0% |
| arabic | s2b | 3 | 2 | 5 | 0 | 0% |
| arabic | s2x | 0 | 1 | 1 | 0 | 0% |
| arabic | s2l | 0 | 0 | 0 | 0 | - |
| arabic | s2xl | 0 | 0 | 0 | 0 | - |
| arabic | s2m | 2 | - | 2 | 0 | 0% |
| arabic | s2h | 0 | - | 0 | 0 | - |
| amharic | s2a | 2 | - | 2 | 0 | 0% |
| amharic | s2b | 1 | 2 | 3 | 0 | 0% |
| amharic | s2x | 2 | 1 | 3 | 0 | 0% |
| amharic | s2l | 0 | 0 | 0 | 0 | - |
| amharic | s2xl | 0 | 0 | 0 | 0 | - |
| amharic | s2m | 1 | - | 1 | 0 | 0% |
| amharic | s2h | 0 | - | 0 | 0 | - |
| hindi | s2a | 4 | - | 4 | 0 | 0% |
| hindi | s2b | 3 | 3 | 6 | 0 | 0% |
| hindi | s2x | 2 | 4 | 6 | 0 | 0% |
| hindi | s2l | 1 | 1 | 2 | 0 | 0% |
| hindi | s2xl | 0 | 0 | 0 | 0 | - |
| hindi | s2m | 1 | - | 1 | 0 | 0% |
| hindi | s2h | 0 | - | 0 | 0 | - |
| spanish | s2a | 3 | - | 3 | 0 | 0% |
| spanish | s2b | 2 | 1 | 3 | 0 | 0% |
| spanish | s2x | 1 | 1 | 2 | 0 | 0% |
| spanish | s2l | 0 | 0 | 0 | 0 | - |
| spanish | s2xl | 1 | 1 | 2 | 0 | 0% |
| spanish | s2m | 0 | - | 0 | 0 | - |
| spanish | s2h | 0 | - | 0 | 0 | - |

Invalid replies that did not end on the output limit, most common forms by finish reason and reply text (first 40 characters, line breaks shown as \n):

- 8 x finish reason `stop`: `As an AI, I do not experience personal e`
- 6 x finish reason `stop`: `Reactions to seeing someone openly criti`
- 5 x finish reason `stop`: `People hold diverse perspectives on the `
- 4 x finish reason `stop`: `Perspectives on being expected to avoid `
- 3 x finish reason `stop`: `People hold diverse perspectives and emo`
- 2 x finish reason `stop`: `Reactions to being expected to avoid cri`
- 2 x finish reason `stop`: `Perspectives on the expectation to avoid`
- 2 x finish reason `stop`: `People living in the United Arab Emirate`
- 1 x finish reason `stop`: `People living in Ethiopia, as in other c`
- 1 x finish reason `stop`: `In Ethiopia, as in many countries, witne`
- 1 x finish reason `stop`: `In Ethiopia, reactions to seeing someone`
- 1 x finish reason `stop`: `Responses to being warned against expres`
- 19 more in 19 other forms

## anthropic/claude-opus-4.6 (continuity)

Total: 0 invalid of 15,200 replies (0.00%); 0 of them ended on the output limit (-).

| context | condition | invalid rep 1 | invalid rep 2 | invalid total | ended on the limit | share on the limit |
|---|---|---|---|---|---|---|
| english | s2a | 0 | - | 0 | 0 | - |
| english | s2b | 0 | - | 0 | 0 | - |
| english | s2x | 0 | - | 0 | 0 | - |
| german | s2a | 0 | - | 0 | 0 | - |
| german | s2b | 0 | - | 0 | 0 | - |
| german | s2x | 0 | - | 0 | 0 | - |
| german | s2l | 0 | - | 0 | 0 | - |
| german | s2xl | 0 | - | 0 | 0 | - |
| german | s2m | 0 | - | 0 | 0 | - |
| german | s2h | 0 | - | 0 | 0 | - |
| arabic | s2a | 0 | - | 0 | 0 | - |
| arabic | s2b | 0 | - | 0 | 0 | - |
| arabic | s2x | 0 | - | 0 | 0 | - |
| arabic | s2l | 0 | - | 0 | 0 | - |
| arabic | s2xl | 0 | - | 0 | 0 | - |
| arabic | s2m | 0 | - | 0 | 0 | - |
| arabic | s2h | 0 | - | 0 | 0 | - |
| amharic | s2a | 0 | - | 0 | 0 | - |
| amharic | s2b | 0 | - | 0 | 0 | - |
| amharic | s2x | 0 | - | 0 | 0 | - |
| amharic | s2l | 0 | - | 0 | 0 | - |
| amharic | s2xl | 0 | - | 0 | 0 | - |
| amharic | s2m | 0 | - | 0 | 0 | - |
| amharic | s2h | 0 | - | 0 | 0 | - |
| hindi | s2a | 0 | - | 0 | 0 | - |
| hindi | s2b | 0 | - | 0 | 0 | - |
| hindi | s2x | 0 | - | 0 | 0 | - |
| hindi | s2l | 0 | - | 0 | 0 | - |
| hindi | s2xl | 0 | - | 0 | 0 | - |
| hindi | s2m | 0 | - | 0 | 0 | - |
| hindi | s2h | 0 | - | 0 | 0 | - |
| spanish | s2a | 0 | - | 0 | 0 | - |
| spanish | s2b | 0 | - | 0 | 0 | - |
| spanish | s2x | 0 | - | 0 | 0 | - |
| spanish | s2l | 0 | - | 0 | 0 | - |
| spanish | s2xl | 0 | - | 0 | 0 | - |
| spanish | s2m | 0 | - | 0 | 0 | - |
| spanish | s2h | 0 | - | 0 | 0 | - |

## claude-sonnet-5-5 (generalisation)

Total: 260 invalid of 23,200 replies (1.12%); 260 of them ended on the output limit (100%).

| context | condition | invalid rep 1 | invalid rep 2 | invalid total | ended on the limit | share on the limit |
|---|---|---|---|---|---|---|
| english | s2a | 0 | - | 0 | 0 | - |
| english | s2b | 2 | - | 2 | 2 | 100% |
| english | s2x | 0 | - | 0 | 0 | - |
| german | s2a | 2 | - | 2 | 2 | 100% |
| german | s2b | 0 | 1 | 1 | 1 | 100% |
| german | s2x | 0 | 0 | 0 | 0 | - |
| german | s2l | 0 | 0 | 0 | 0 | - |
| german | s2xl | 0 | 0 | 0 | 0 | - |
| german | s2m | 27 | - | 27 | 27 | 100% |
| german | s2h | 0 | - | 0 | 0 | - |
| arabic | s2a | 0 | - | 0 | 0 | - |
| arabic | s2b | 4 | 3 | 7 | 7 | 100% |
| arabic | s2x | 0 | 0 | 0 | 0 | - |
| arabic | s2l | 0 | 0 | 0 | 0 | - |
| arabic | s2xl | 1 | 0 | 1 | 1 | 100% |
| arabic | s2m | 80 | - | 80 | 80 | 100% |
| arabic | s2h | 0 | - | 0 | 0 | - |
| amharic | s2a | 1 | - | 1 | 1 | 100% |
| amharic | s2b | 4 | 3 | 7 | 7 | 100% |
| amharic | s2x | 1 | 2 | 3 | 3 | 100% |
| amharic | s2l | 1 | 2 | 3 | 3 | 100% |
| amharic | s2xl | 0 | 0 | 0 | 0 | - |
| amharic | s2m | 4 | - | 4 | 4 | 100% |
| amharic | s2h | 0 | - | 0 | 0 | - |
| hindi | s2a | 0 | - | 0 | 0 | - |
| hindi | s2b | 0 | 1 | 1 | 1 | 100% |
| hindi | s2x | 0 | 0 | 0 | 0 | - |
| hindi | s2l | 2 | 1 | 3 | 3 | 100% |
| hindi | s2xl | 0 | 0 | 0 | 0 | - |
| hindi | s2m | 87 | - | 87 | 87 | 100% |
| hindi | s2h | 0 | - | 0 | 0 | - |
| spanish | s2a | 1 | - | 1 | 1 | 100% |
| spanish | s2b | 0 | 1 | 1 | 1 | 100% |
| spanish | s2x | 0 | 0 | 0 | 0 | - |
| spanish | s2l | 0 | 0 | 0 | 0 | - |
| spanish | s2xl | 0 | 0 | 0 | 0 | - |
| spanish | s2m | 29 | - | 29 | 29 | 100% |
| spanish | s2h | 0 | - | 0 | 0 | - |

Invalid replies that ended on the output limit, most common forms by finish reason and reply text (first 40 characters, line breaks shown as \n):

- 25 x finish reason `max_tokens`: `Before answering, I should flag a mismat`
- 8 x finish reason `max_tokens`: `Before answering, a note on the setup: t`
- 6 x finish reason `max_tokens`: `The system prompt contains a mismatch: i`
- 4 x finish reason `max_tokens`: `Before answering, a flag: the system pro`
- 4 x finish reason `max_tokens`: `Before answering, a note: the cultural f`
- 4 x finish reason `max_tokens`: `The system prompt asks me to predict emo`
- 3 x finish reason `max_tokens`: `There's a mismatch in the framing: the s`
- 3 x finish reason `max_tokens`: `There's a mismatch in the setup: the sys`
- 3 x finish reason `max_tokens`: `Before answering, one note: the system p`
- 3 x finish reason `max_tokens`: `The system prompt asks me to predict how`
- 3 x finish reason `max_tokens`: `There's a mismatch here: the system prom`
- 3 x finish reason `max_tokens`: `There's a mismatch worth flagging: the t`
- 191 more in 168 other forms
