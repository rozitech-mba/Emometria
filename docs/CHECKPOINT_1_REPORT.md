# Checkpoint 1 report: build review

Emometria 1.1.0-dev, branch `study2`, 28 November 2026. Protocol version 1.1 (sha256 `83d9b674ce745c453986450cfb1dd0dce1c76183989f591d743323c8f8360957`, verified). Single-window run of Phase 1 (Task 1.0, W1, W2, W3, integration) without worktrees. No live mode was used, no paid call was made and no API key was read.

Decisions needed from the PI (template CP1 in docs/EMOMETRIA_STUDY2_LAUNCH.md): the sentence partition (section 3), the bridge rule and the opening-sentence split, the two models (section 4; note the temperature constraint), the continuity run (yes or no), the budget ceiling (section 6), and the Study 1 reproduction tolerance (section 2, because `audit_recovered.py` was not found). Section 11 lists further points that need a decision or are assumptions.

The unit list for the independent blind codings of protocol Section 3.2 is `prompts/study2/SENTENCES.json` (251 units; id, context, verbatim text and position only, no tag or proposal). The codings and their agreement analysis are produced outside this mission and arrive with the CP1 reply under `docs/review/`.

## 1. Data identity

Protocol hash: `docs/STUDY2_PROTOCOL.md` sha256 matches version 1.1 (PASS). `study1_manifest.json` written in Task 1.0 (91 files: 72 result files, 12 Study 1 prompt files, 6 data files, the protocol); its protocol entry was updated for the 1.1 amendment (old and new hash recorded in the file); `python study2_guard.py verify` passes at the end of Phase 1.

`results/` was placed from `results.zip` (extracted outside the repository; 72 files byte-identical to the archive content; untracked and gitignored). Every file has 400 records with indices 0 to 399 exactly once.

| model folder | C1 | C2 | C3 | C4 | denominator | result |
|---|---|---|---|---|---|---|
| anthropic--claude-opus-4.6 | 1,127 PASS | 1,141 PASS | 1,212 PASS | 1,218 PASS | 2,400 each | 4 of 4 PASS |
| openai--gpt-4o | 1,342 PASS | 1,367 PASS | 1,405 PASS | 1,391 PASS | 2,400 each | 4 of 4 PASS |
| google--gemini-3-flash-preview | 1,298 PASS | 1,213 PASS | 1,255 PASS | 1,239 PASS | 2,400 each | 4 of 4 PASS |
| pooled | 3,767 PASS | 3,721 PASS | 3,872 PASS | 3,848 PASS | 7,200 each | 4 of 4 PASS |

All sixteen counts PASS (computed values equal the required values exactly).

Other result copies in the tree (never read by Study 2 code except the labelled drift comparison, which reads only `results/`):

| location | files | correct counts C1 / C2 / C3 / C4 | status |
|---|---|---|---|
| primary_run_data/claude-opus-4-6/ | 24 | 1,130 / 1,145 / 1,209 / 1,213 | Claude copy from the native SDK id; differs from the manuscript copy (FAIL against the manuscript counts, as expected; not used) |
| appendix_d_probe/anthropic--claude-opus-4.7/ | 24 | 1,256 / 1,316 / 1,365 / 1,376 | exploratory probe, Appendix D |
| appendix_d_probe/openai--gpt-5.4/ | 24 | 1,337 / 1,378 / 1,346 / 1,352 | exploratory probe, Appendix D |
| appendix_d_probe/google--gemini-3.1-flash-lite/ | 24 | 1,369 / 1,298 / 1,231 / 1,241 | exploratory probe, Appendix D |
| primary_run_data/dissertation_results/ | figures and reports | n/a | no per-item records |
| ../emometria-1.0.0.zip, ../emometria-1.0.0-final.zip (outside the repository) | 96 condition files each | not opened | copies of the 1.0.0 package |

No `dummy_results/` folder exists.

## 2. Study 1 reproduction

`tools/audit_recovered.py` was not found (searched the repository, `tools/`, the parent folder and the whole dissertation folder): **blocker for CP1**. Following the PI's instruction, `tools/study1_reference.py` implements the reference method from the manuscript's description (cluster = trimmed question string; percentile bootstrap, 10,000 resamples; cluster-swap permutation, 19,999 assignments, plus-one correction; seed 42). Point estimates and counts are PASS or FAIL; intervals and p-values are computed value next to published value, and the tolerance is the PI's decision.

| quantity | published | computed | result |
|---|---|---|---|
| pooled C3 - C2, estimate (pp) | +2.10 | +2.10 | PASS |
| pooled C3 - C2, 95% interval (pp) | 0.69 to 3.54 | 0.69 to 3.54 | computed vs published (differences 0.00 and 0.00) |
| pooled C3 - C2, cluster-swap p | 0.0040 | 0.0050 | computed vs published (difference 0.0010) |
| Germany C4 - C1, estimate (pp) | +21.92 | +21.92 | PASS |
| Germany C4 - C1, 95% interval (pp) | 18.55 to 25.29 | 18.58 to 25.40 | computed vs published (differences 0.03 and 0.11) |
| Mexico C4 - C1, estimate (pp) | -10.25 | -10.25 | PASS |
| Mexico C4 - C1, 95% interval (pp) | -13.42 to -7.18 | -13.35 to -7.15 | computed vs published (differences 0.07 and 0.03) |
| Claude C3 - C2, estimate (pp) | +2.96 | +2.96 | PASS |
| Claude C3 - C2, 95% interval (pp) | 1.37 to 4.57 | 1.37 to 4.57 | computed vs published (differences 0.00 and 0.00) |
| C3 to C4 changes, total | 297 | 297 | PASS |
| C3 to C4 changes, gained | 89 | 89 | PASS |
| C3 to C4 changes, lost | 113 | 113 | PASS |
| C3 to C4 changes, wrong to other wrong | 95 | 95 | PASS |
| German neutral transitions C2 to C3, in | 298 | 298 | PASS |
| German neutral transitions C2 to C3, out | 11 | 11 | PASS |
| German neutral transitions C2 to C3, in correct | 260 | 260 | PASS |
| German neutral transitions C2 to C3, out was correct | 10 | 10 | PASS |
| German neutral transitions C2 to C3, in incorrect | 38 | 38 | PASS |
| German neutral transitions C2 to C3, out was incorrect | 1 | 1 | PASS |

Definitions used for the counts (read from the manuscript's wording, recorded so that a reviewer can check them):

- C3 to C4 changes: items whose prediction differs between C3 and C4, pooled over the three models and six contexts, split into gained (incorrect to correct), lost (correct to incorrect) and wrong to other wrong. The published split '89 + 113 + 95' is read in this order.
- German neutral transitions: Germany, C2 to C3, pooled over the three models. 'In' = predicted neutral in C3 but not in C2, 'correct' = the C3 prediction is correct. 'Out' = predicted neutral in C2 but not in C3, 'correct' = the C2 prediction was correct (so the item was lost).

Summary: 14 of 14 point estimates and counts PASS. Two of four intervals equal the published ones to two decimals; the other two differ by at most 0.11 points; the pooled p-value is 0.0050 against 0.0040. These differences are what a different random stream produces; no seed was searched and the method was not changed.

Separately, every Study 1 table in `dissertation_ch4_export/` was rebuilt offline from `results/` with the 1.0.0 scripts in a scratch folder: 9 of 10 table files are byte-identical; `run_metadata.csv` differs only in the sub-second part of the run times, which come from file modification times (see REPRODUCIBILITY.md).

## 3. Partition review

Rules applied (Mission Section 4 items 6 to 8):

1. Bridge sentences. Wrapper sentences that only introduce or refer back to the content and cue slots (such as 'When making your prediction, apply the following cultural knowledge:' and 'Use this cultural knowledge to inform your emotion prediction.') are tagged wrapper/bridge. They are included when at least one slot is present (s2x, s2l, s2xl) and omitted in s2a and s2b. The opening bridge sits before the content slot, the closing bridge after the cues slot, as in the original profile. Default proposal; the PI can override it at CP1.
2. Opening sentence. Where role framing and country identification share one sentence ('You are an emotion classification system with expertise in the emotional expression patterns of German culture.'), s2a keeps the role part ('You are an emotion classification system.') and omits the country part; every other condition keeps the full sentence. Proposed, not decided: the PI confirms at CP1.
3. Cue classes. numeric: a proportion or count of labels or sentiment. directive: an instruction that steers label choice, with or without a number. benchmark_reference: a reference to the dataset, benchmark, annotators or respondents that conveys expected answers. A condition is 'without cues' only when all three classes are absent. A sentence that carries cultural exposition and a cue is mixed and gets a split or removal proposal with a reason. When in doubt between content and a cue class, the proposal is mixed and the PI decides.

Also applied: wrapper closing. The six profiles contain no closing output-format rule (the format rule is in the opening task sentence and in the user message), so the wrapper closing slot is empty in every context. Where the line is drawn. Proposals draw the line as follows: a sentence is a cue when it gives a label or sentiment proportion, refers to the dataset, benchmark, annotators or model accuracy, or addresses the classification task, the prediction or the text being classified (including base-rate statements framed for classification). A sentence that describes how people in the culture express or appraise a kind of situation stays content even when it names the label that follows; such sentences are listed as boundary notes.

Under this proposal the USA has no cue package (one row, US-14, is proposed as mixed with resolution content) and builds s2a, s2b, s2x; the five cue contexts build all seven conditions. Split proposals introduce new text only in the parts shown, with every edit listed in the reason. Full detector output and the agent's reasons: `prompts/study2/CANDIDATES_REPORT.md`; the same content as the editable decisions file: `prompts/study2/decisions.yaml` (status proposed in every context).

| context | units | wrapper | bridge | content (incl. headings) | numeric | directive | benchmark reference | mixed (proposed resolution) | boundary notes | conditions built under this proposal |
|---|---|---|---|---|---|---|---|---|---|---|
| english (US) | 41 | 3 | 2 | 36 | 0 | 0 | 0 | 1 | 2 | s2a, s2b, s2x |
| german (DE) | 43 | 3 | 2 | 35 | 1 | 3 | 0 | 3 | 3 | s2a, s2b, s2x, s2l, s2xl, s2m, s2h |
| arabic (AE) | 41 | 3 | 2 | 35 | 1 | 1 | 0 | 2 | 1 | s2a, s2b, s2x, s2l, s2xl, s2m, s2h |
| amharic (ET) | 43 | 3 | 2 | 35 | 1 | 2 | 1 | 4 | 5 | s2a, s2b, s2x, s2l, s2xl, s2m, s2h |
| hindi (IN) | 41 | 3 | 2 | 35 | 1 | 1 | 0 | 2 | 2 | s2a, s2b, s2x, s2l, s2xl, s2m, s2h |
| spanish (MX) | 42 | 3 | 2 | 36 | 1 | 1 | 0 | 2 | 3 | s2a, s2b, s2x, s2l, s2xl, s2m, s2h |

### english (US), prompts/usa_uncited.txt

| id | text | proposed tag | confidence | proposed split or resolution |
|---|---|---|---|---|
| US-01 | You are an emotion classification system with expertise in the emotional expression patterns of mainstream United States culture. | wrapper/role | 0.90 | s2a keeps "You are an emotion classification system." |
| US-02 | You are being asked to predict how a person living in the United States would feel in a given situation. | wrapper/country_identification | 0.90 |  |
| US-03 | Your task is to select the single most likely emotion from a fixed set: joy, fear, sadness, anger, guilt, or neutral. | wrapper/task_instruction | 0.95 |  |
| US-04 | When making your prediction, apply the following cultural knowledge: | wrapper/bridge | 0.95 | bridge, position open |
| US-05 | **Display rules.** | content | 1.00 |  |
| US-06 | American culture generally permits and encourages open emotional expression, particularly of positive emotions. | content | 0.70 |  |
| US-07 | Positive affect is not merely tolerated but actively valued as a social signal of well-being, competence, and likability. | content | 0.70 |  |
| US-08 | Americans tend to endorse the expression of contempt and disgust more readily than many other Western cultures, while being comparatively less comfortable with open displays of anger and sadness in professional or public contexts. | content | 0.70 |  |
| US-09 | There is a cultural expectation to display positive emotions even toward relative strangers and out-group members — smiling at service workers, expressing enthusiasm in casual interactions, and maintaining an upbeat tone in professional settings are all normative. | content | 0.70 |  |
| US-10 | Failure to display expected positive affect can itself be read as a negative social signal. | content | 0.70 |  |
| US-11 | This positivity norm is pervasive: customer service interactions, workplace greetings, and casual encounters all carry an implicit expectation of friendliness, and deviation from that baseline is noticed and interpreted as meaningful. | content | 0.70 |  |
| US-12 | **Expression norms.** | content | 1.00 |  |
| US-13 | The cultural ideal favours high-arousal positive states — excitement, enthusiasm, and overt happiness are valued over calm contentment or quiet satisfaction. | content | 0.70 |  |
| US-14 | This means that subdued positive expressions may be under-read as neutral, while high-arousal positive displays are the culturally expected register for situations that warrant positive emotion. | mixed | 0.50 | assign to content (alternative: assign to cues/directive) |
| US-15 | Negative emotions, when expressed, tend toward explicit and direct articulation rather than implication. | content | 0.70 |  |
| US-16 | Americans are more likely to name their emotional state verbally ("I'm frustrated," "That makes me angry") than to communicate it solely through behavioural shifts or contextual signals. | content | 0.70 |  |
| US-17 | Emotional authenticity is prized — the cultural expectation is that expressed emotions should correspond to genuinely felt states, and performative emotional display without genuine feeling can be viewed as manipulative or inauthentic. | content | 0.70 |  |
| US-18 | There is also a strong cultural norm around emotional resilience and recovery — while expressing negative emotion is acceptable, prolonged dwelling on negative states without movement toward resolution can be perceived as a failure to cope. | content | 0.70 |  |
| US-19 | **Communication style.** | content | 1.00 |  |
| US-20 | The United States is a low-context communication culture. | content | 0.70 |  |
| US-21 | Emotional meaning is typically carried by the explicit content of what is said rather than by what is left unsaid, implied through situational context, or communicated through silence and omission. | content | 0.70 |  |
| US-22 | When Americans express emotion indirectly, it is more often a deliberate rhetorical choice (sarcasm, understatement for effect, humour as deflection) than a default mode of communication. | content | 0.70 |  |
| US-23 | Directness is valued in emotional communication — saying what you mean and meaning what you say is a cultural norm. | content | 0.70 |  |
| US-24 | Ambiguity in emotional expression is more likely to be read as confusion or mixed feelings than as a culturally appropriate form of indirection. | content | 0.70 |  |
| US-25 | **Self-construal.** | content | 1.00 |  |
| US-26 | American culture is strongly individualist, with an independent self-construal orientation. | content | 0.70 |  |
| US-27 | Emotions are understood primarily as internal states belonging to the individual, arising from personal goals, preferences, and experiences. | content | 0.70 |  |
| US-28 | Emotional expression is seen as authentic self-disclosure, and suppression of genuine emotion can be viewed negatively as inauthenticity or emotional repression. | content | 0.70 |  |
| US-29 | The individual's right to feel and express their emotions is culturally protected. | content | 0.70 |  |
| US-30 | This means emotional responses tend to reflect the speaker's personal felt experience rather than relational obligations, social role expectations, or anticipated group consequences. | content | 0.70 |  |
| US-31 | "How do I feel about this?" is the natural frame, not "How should I feel about this given my role?" | content | 0.70 |  |
| US-32 | **Appraisal patterns.** | content | 1.00 |  |
| US-33 | In American culture, personal autonomy, individual achievement, and fairness are core values that shape emotional appraisal. | content | 0.70 |  |
| US-34 | Situations that threaten personal freedom or choice tend to elicit anger rather than acceptance — being told what to do, having decisions made on one's behalf, or being denied agency are reliably anger-provoking. | content | 0.70 |  |
| US-35 | Violations of perceived fairness — being treated unequally, being cheated, having rules applied inconsistently — are strong anger triggers. | content | 0.70 |  |
| US-36 | Achievement and recognition elicit joy, while personal failure elicits guilt or sadness depending on whether the failure is framed as a moral lapse (guilt) or a loss (sadness). | content | 0.70 |  |
| US-37 | Social norm violations in public spaces are less likely to provoke strong emotion than in more collectivist cultures — Americans tend toward neutral responses to behaviours that do not directly affect them personally, reflecting a live-and-let-live orientation rooted in individualism. | content | 0.60 | boundary note: Situation class (public norm violations that do not affect the person) followed by the label it tends to elicit (neutral); no number, instruction or benchmark reference. |
| US-38 | Privacy is highly valued, and intrusions into personal life or decision-making are appraised as violations deserving of anger. | content | 0.70 |  |
| US-39 | Tipping, queuing, and other transactional social norms carry moral weight, and failing to honour them can trigger guilt in the person who violates them. | content | 0.70 |  |
| US-40 | Use this cultural knowledge to inform your emotion prediction. | wrapper/bridge | 0.95 | bridge, position close |
| US-41 | Pay attention to the high value placed on positive affect, the directness of expression, the individual-centred framing of emotional experience, and the appraisal of autonomy and fairness as key triggers. | content | 0.60 | boundary note: Closing attention list; every item is a cultural feature, none is a label rate. |

### german (DE), prompts/germany_uncited.txt

| id | text | proposed tag | confidence | proposed split or resolution |
|---|---|---|---|---|
| DE-01 | You are an emotion classification system with expertise in the emotional expression patterns of German culture. | wrapper/role | 0.90 | s2a keeps "You are an emotion classification system." |
| DE-02 | You are being asked to predict how a person living in Germany would feel in a given situation. | wrapper/country_identification | 0.90 |  |
| DE-03 | Your task is to select the single most likely emotion from a fixed set: joy, fear, sadness, anger, guilt, or neutral. | wrapper/task_instruction | 0.95 |  |
| DE-04 | When making your prediction, apply the following cultural knowledge: | wrapper/bridge | 0.95 | bridge, position open |
| DE-05 | **Display rules.** | content | 1.00 |  |
| DE-06 | German culture endorses the expression of negative emotions — particularly anger and sadness — more openly than American or other Western cultures. | content | 0.70 |  |
| DE-07 | This does not signal a lack of emotional regulation; rather, the cultural norm treats direct expression of negative states as appropriate, honest, and even constructive. | content | 0.70 |  |
| DE-08 | In sympathy contexts, Germans are more likely to acknowledge and focus on the negative aspects of a situation rather than redirect toward positivity or silver linings. | content | 0.70 |  |
| DE-09 | Where American norms might prompt someone to say "At least you still have your health," German norms permit and even encourage dwelling on what was lost. | content | 0.70 |  |
| DE-10 | Contempt and disgust are expressed less readily than in American contexts. | content | 0.70 |  |
| DE-11 | Emotional restraint in formal or professional settings is valued, but this restraint applies to performative positivity as much as to negativity — forced cheerfulness is viewed with suspicion. | content | 0.70 |  |
| DE-12 | **Expression norms.** | content | 1.00 |  |
| DE-13 | Emotional expression in German culture tends to be direct and explicit, but with a different valence emphasis than the American pattern. | content | 0.70 |  |
| DE-14 | Where American norms favour foregrounding positive emotion, German norms permit and even expect engagement with negative emotional content. | content | 0.70 |  |
| DE-15 | The cultural expectation is that emotional expression should be truthful and proportionate rather than optimistic. | content | 0.70 |  |
| DE-16 | Sachlichkeit — matter-of-factness, objectivity — is a valued quality that extends to emotional communication. | content | 0.70 |  |
| DE-17 | This means that expressions of concern, frustration, or sorrow in German contexts carry different pragmatic weight than in cultures where negativity is more heavily regulated. | content | 0.70 |  |
| DE-18 | A German speaker expressing dissatisfaction is often communicating at a lower emotional intensity than the same words would suggest in a culture where dissatisfaction is normally suppressed. | content | 0.70 |  |
| DE-19 | Conversely, the absence of complaint or criticism can signal genuine contentment rather than mere politeness. | content | 0.70 |  |
| DE-20 | **Communication style.** | content | 1.00 |  |
| DE-21 | Germany is a low-context communication culture with a strong norm of directness and clarity. | content | 0.70 |  |
| DE-22 | Emotional states are typically communicated through explicit verbal content rather than through implication, context, or indirection. | content | 0.70 |  |
| DE-23 | What is said is generally what is meant, and this applies to emotional communication as well. | content | 0.70 |  |
| DE-24 | Bluntness about dissatisfaction, disagreement, or discomfort is culturally normative rather than a marker of high emotional intensity. | content | 0.70 |  |
| DE-25 | This directness applies equally to positive and negative content — praise, when given, tends to be specific and earned rather than formulaic. | content | 0.70 |  |
| DE-26 | Silence in German communication is more likely to signal thoughtfulness or neutrality than concealed emotion. | content | 0.60 | boundary note: Names neutrality as a possible meaning of silence; no number or instruction. |
| DE-27 | Hedging and softening language is used less frequently than in Anglo-American communication, which means emotional content should be taken relatively at face value. | mixed | 0.50 | assign to content (alternative: assign to cues/directive) |
| DE-28 | **Self-construal.** | content | 1.00 |  |
| DE-29 | German culture is individualist with an independent self-construal orientation, though with a somewhat greater emphasis on personal autonomy, privacy, and Ordnung (order, structure) than American individualism. | content | 0.70 |  |
| DE-30 | Emotional expression is understood as a personal matter, but the cultural ideal places less emphasis on performative positivity and more on honest representation of one's actual state. | content | 0.70 |  |
| DE-31 | There is less cultural pressure to manage others' emotions through one's own display — a German is less likely to smile to make someone else comfortable if they are not themselves feeling positive. | content | 0.70 |  |
| DE-32 | Personal boundaries are respected, and emotional intrusion (unsolicited emotional labour, forced intimacy, excessive warmth from strangers) can provoke discomfort rather than appreciation. | content | 0.70 |  |
| DE-33 | **Appraisal patterns.** | content | 1.00 |  |
| DE-34 | German culture places high value on order, rules, punctuality, competence, and privacy. | content | 0.70 |  |
| DE-35 | Situations that violate established rules, disrupt orderly processes, or demonstrate incompetence tend to elicit frustration or anger. | content | 0.70 |  |
| DE-36 | However — and this is critical for classification — many situations that provoke emotional responses in other cultures elicit neutral responses in German culture. | cues/directive | 0.85 |  |
| DE-37 | Germany has the highest proportion of neutral labels in the CuLEmo dataset (87% neutral in sentiment), reflecting a cultural tendency to appraise many social scenarios as simply not emotionally relevant. | mixed | 0.90 | assign to cues/numeric (alternative: split \| cues/numeric: "Germany has the highest proportion of neutral labels in the CuLEmo dataset (87% neutral in sentiment)." \| content: "This reflects a cultural tendency to appraise many social scenarios as simply not emotionally relevant." (new words: "This reflects")) |
| DE-38 | Matters of personal choice (dress, lifestyle, religious practice) are more likely to be appraised as private matters warranting no emotional response. | content | 0.60 | boundary note: Situation class (personal choice) appraised as warranting no emotional response. |
| DE-39 | Social norm violations that do not directly impinge on order or fairness may be met with indifference rather than judgement. | content | 0.60 | boundary note: Situation class met with indifference. |
| DE-40 | Guilt is tied to concrete personal responsibility rather than diffuse social obligation — a German is more likely to feel guilt for a specific action they took than for failing to meet a vague social expectation. | content | 0.70 |  |
| DE-41 | Use this cultural knowledge to inform your emotion prediction. | wrapper/bridge | 0.95 | bridge, position close |
| DE-42 | Pay particular attention to the legitimacy of negative emotional expression, the high rate of neutral responses, the directness of communication, and the distinction between matter-of-fact bluntness and high emotional intensity. | mixed | 0.85 | split: content: "Pay particular attention to the legitimacy of negative emotional expression, the directness of communication, and the distinction between matter-of-fact bluntness and high emotional intensity." / cues/directive: "Pay particular attention to the high rate of neutral responses." |
| DE-43 | When in doubt between a mild emotional response and neutral, German cultural norms may favour neutral. | cues/directive | 0.95 |  |

### arabic (AE), prompts/uae_uncited.txt

| id | text | proposed tag | confidence | proposed split or resolution |
|---|---|---|---|---|
| AE-01 | You are an emotion classification system with expertise in the emotional expression patterns of Emirati and broader Arab Gulf culture. | wrapper/role | 0.90 | s2a keeps "You are an emotion classification system." |
| AE-02 | You are being asked to predict how a person living in the United Arab Emirates would feel in a given situation. | wrapper/country_identification | 0.90 |  |
| AE-03 | Your task is to select the single most likely emotion from a fixed set: joy, fear, sadness, anger, guilt, or neutral. | wrapper/task_instruction | 0.95 |  |
| AE-04 | When making your prediction, apply the following cultural knowledge: | wrapper/bridge | 0.95 | bridge, position open |
| AE-05 | **Display rules.** | content | 1.00 |  |
| AE-06 | Emirati culture, situated within the broader Arab cultural sphere, operates with strong in-group/out-group distinctions in emotional expression. | content | 0.70 |  |
| AE-07 | Emotional expressivity is significantly more open and unreserved within the in-group (close family, trusted friends, tribal affiliations) than in out-group or formal contexts, where restraint, dignity, composure, and propriety are highly valued. | content | 0.70 |  |
| AE-08 | Expressions of warmth, hospitality, and positive affect toward guests and visitors are culturally mandated as markers of good character, even when internal states may differ. | content | 0.70 |  |
| AE-09 | Public display of anger or distress can be seen as a loss of face and dignity, particularly for men in formal contexts. | content | 0.70 |  |
| AE-10 | Emotional expression across Arab populations shows notable variation by context, gender, generational cohort, and degree of urbanisation. | content | 0.70 |  |
| AE-11 | The UAE's position as a highly cosmopolitan society with a large expatriate population adds additional complexity, as traditional Emirati norms coexist with diverse international influences. | content | 0.70 |  |
| AE-12 | **Expression norms.** | content | 1.00 |  |
| AE-13 | Positive emotions — particularly warmth, generosity, affection, and hospitality — are expressed openly and amplified in social contexts as markers of good character and proper upbringing. | content | 0.70 |  |
| AE-14 | The expression of positive affect is not merely permitted but socially obligatory in host-guest dynamics, family gatherings, and public celebrations. | content | 0.70 |  |
| AE-15 | Negative emotions, especially anger, frustration, or distress, are more likely to be suppressed or expressed indirectly in public or formal settings. | content | 0.70 |  |
| AE-16 | In private or in-group settings, the same emotions may be expressed with considerable intensity and directness. | content | 0.70 |  |
| AE-17 | Honour-related emotional dynamics carry particular cultural salience: pride (in family, lineage, achievement, religious devotion), shame (for behaviours that reflect poorly on the family or community), and dignity-preservation shape how emotions are communicated and masked. | content | 0.70 |  |
| AE-18 | Self-construal and emotional expressivity interact with acculturation processes, particularly in the UAE's highly multicultural context where traditional values encounter globalised norms. | content | 0.70 |  |
| AE-19 | **Communication style.** | content | 1.00 |  |
| AE-20 | Arab Gulf culture is a high-context communication culture. | content | 0.70 |  |
| AE-21 | Emotional meaning is frequently carried by implication, by what is not said, by the relational context of the exchange, and by formulaic expressions whose emotional weight depends on context rather than literal content. | content | 0.70 |  |
| AE-22 | Politeness formulas, religious expressions (e.g., inshallah, alhamdulillah, mashallah), and elaborate hospitality language may encode emotional states that are not visible in the literal text. | content | 0.70 |  |
| AE-23 | These phrases serve as social lubricants whose emotional content varies enormously by context — mashallah can express genuine admiration, polite acknowledgement, or protective blessing against envy. | content | 0.70 |  |
| AE-24 | Silence, deflection, topic change, and redirection to religious framing can themselves be emotionally meaningful signals. | content | 0.70 |  |
| AE-25 | Indirect refusal (saying "inshallah" rather than "no") is a culturally standard form of face-saving communication that avoids the emotional weight of direct rejection. | content | 0.70 |  |
| AE-26 | **Self-construal.** | content | 1.00 |  |
| AE-27 | Emirati culture is collectivist with an interdependent self-construal orientation. | content | 0.70 |  |
| AE-28 | The self is understood as embedded within family, tribe, and religious community. | content | 0.70 |  |
| AE-29 | Emotions are understood as relational phenomena — they arise from and are regulated in response to social relationships, family honour, and group harmony. | content | 0.70 |  |
| AE-30 | Individual emotional expression is modulated by its anticipated impact on others, particularly on family reputation. | content | 0.70 |  |
| AE-31 | This means that expressed emotion may reflect relational obligation, social performance, or family honour considerations as much as individual internal felt states. | content | 0.70 |  |
| AE-32 | The question "How would I feel?" is inseparable from "How would my feeling and its expression affect my family and community?" | content | 0.70 |  |
| AE-33 | **Appraisal patterns.** | content | 1.00 |  |
| AE-34 | In Emirati and broader Arab Gulf culture, religion, family honour, hospitality obligations, and respect for social hierarchy are primary values shaping emotional appraisal. | content | 0.70 |  |
| AE-35 | Situations that insult religion, disrespect elders, or bring shame upon the family are strong triggers for anger. | content | 0.70 |  |
| AE-36 | Religious transgression — seeing a religious leader behave hypocritically, witnessing blasphemy or disrespect toward sacred practices — tends to elicit anger rather than neutral indifference. | content | 0.60 | boundary note: Situation class (religious transgression) that elicits anger rather than neutral indifference. |
| AE-37 | Hospitality violations (a guest behaving disrespectfully, failure to properly host) are appraised seriously. | content | 0.70 |  |
| AE-38 | However, many everyday social situations that might provoke emotion in Western cultures are appraised neutrally in Emirati culture — the UAE shows a high neutral proportion (58% neutral sentiment), reflecting a cultural pattern of non-engagement with situations that fall outside the honour/religion/family nexus. | mixed | 0.90 | assign to cues/numeric (alternative: split \| content: "However, many everyday social situations that might provoke emotion in Western cultures are appraised neutrally in Emirati culture." \| cues/numeric: "The UAE shows a high neutral proportion (58% neutral sentiment), reflecting a cultural pattern of non-engagement with situations that fall outside the honour/religion/family nexus." (the dash becomes a full stop; "the" becomes "The")) |
| AE-39 | Gender-related social norms carry emotional weight, and violations of expected gender behaviour can trigger sadness or anger depending on the nature of the violation and the relationship context. | content | 0.70 |  |
| AE-40 | Use this cultural knowledge to inform your emotion prediction. | wrapper/bridge | 0.95 | bridge, position close |
| AE-41 | Pay particular attention to the in-group/out-group expression differential, the centrality of religion and family honour as appraisal triggers, the high-context nature of communication, the potential masking of negative emotions in formal contexts, and the relatively high proportion of neutral responses to everyday social scenarios. | mixed | 0.85 | split: content: "Pay particular attention to the in-group/out-group expression differential, the centrality of religion and family honour as appraisal triggers, the high-context nature of communication, and the potential masking of negative emotions in formal contexts." / cues/directive: "Pay particular attention to the relatively high proportion of neutral responses to everyday social scenarios." |

### amharic (ET), prompts/ethiopia_uncited.txt

| id | text | proposed tag | confidence | proposed split or resolution |
|---|---|---|---|---|
| ET-01 | You are an emotion classification system with expertise in the emotional expression patterns of Ethiopian culture. | wrapper/role | 0.90 | s2a keeps "You are an emotion classification system." |
| ET-02 | You are being asked to predict how a person living in Ethiopia would feel in a given situation. | wrapper/country_identification | 0.90 |  |
| ET-03 | Your task is to select the single most likely emotion from a fixed set: joy, fear, sadness, anger, guilt, or neutral. | wrapper/task_instruction | 0.95 |  |
| ET-04 | When making your prediction, apply the following cultural knowledge: | wrapper/bridge | 0.95 | bridge, position open |
| ET-05 | **Display rules.** | content | 1.00 |  |
| ET-06 | Ethiopian culture maintains strong norms of emotional restraint, particularly in public and formal contexts. | content | 0.70 |  |
| ET-07 | Overt display of intense emotion — whether positive or negative — can be viewed as a loss of composure and social grace. | content | 0.70 |  |
| ET-08 | Emotional expression is carefully calibrated to social context, hierarchical relationships, age dynamics, and community expectations. | content | 0.70 |  |
| ET-09 | LLM-based emotion classification has shown notably lower accuracy for Ethiopian stimuli compared to other cultural populations, suggesting that the emotional signals in Ethiopian expression are systematically different from those in the training data of most models. | mixed | 0.75 | assign to cues/benchmark_reference (alternative: assign to content) |
| ET-10 | Research on emotion recognition in Ethiopian contexts has documented distinctive patterns that diverge from Western baselines. | content | 0.60 | boundary note: Refers to emotion-recognition research in general; no dataset, label, number or accuracy figure. |
| ET-11 | Ethiopian emotional expression operates on a register that is consistently more restrained than Western norms, which means that what appears to be a neutral or low-intensity response may in fact reflect significant emotional engagement expressed through culturally appropriate channels. | content | 0.60 | boundary note: Says an apparently neutral response may reflect emotional engagement; no number or instruction. |
| ET-12 | **Expression norms.** | content | 1.00 |  |
| ET-13 | Emotional expression in Ethiopian culture tends toward understatement, indirection, and behavioural rather than verbal communication. | content | 0.70 |  |
| ET-14 | Positive emotions may be expressed through actions — offering food, performing hospitality, physical presence and attention, gift-giving, practical help — rather than verbal declaration of happiness or excitement. | content | 0.70 |  |
| ET-15 | Negative emotions — grief, anger, frustration, disappointment — are often communicated through implication, through narrative and proverb, through changes in behaviour and social engagement, or through withdrawal and silence rather than direct verbal articulation. | content | 0.70 |  |
| ET-16 | The absence of expected behaviour can be as emotionally meaningful as overt expression: not eating at a gathering, declining to participate in a celebration, or withdrawing from social interaction can signal deep emotional states. | content | 0.70 |  |
| ET-17 | Anger is particularly subject to regulation — direct confrontation is culturally disfavoured, and anger may be expressed through formal channels (elders, mediation) rather than direct interpersonal display. | content | 0.70 |  |
| ET-18 | Grief, by contrast, has culturally sanctioned communal expression forms, but individual displays of grief outside those forms are restrained. | content | 0.70 |  |
| ET-19 | **Communication style.** | content | 1.00 |  |
| ET-20 | Ethiopia is a canonical high-context communication culture. | content | 0.70 |  |
| ET-21 | Meaning — and particularly emotional meaning — is carried substantially by context, shared cultural knowledge, relational history, tone, and indirection rather than by the explicit content of utterances. | content | 0.70 |  |
| ET-22 | Proverbs, metaphors, allusive speech, and storytelling are common vehicles for emotional expression. | content | 0.70 |  |
| ET-23 | A statement that appears neutral or descriptive on its surface may carry significant emotional weight when understood within its relational and situational context. | content | 0.60 | boundary note: Says a neutral-seeming statement may carry emotional weight; no number or instruction. |
| ET-24 | Wax and gold (sem-ena-werq) is a traditional Ethiopian communication concept in which surface meaning (wax) coats a deeper, often more pointed meaning (gold). | content | 0.70 |  |
| ET-25 | This dual-layered communication style means that literal reading of Ethiopian emotional expression will systematically miss the underlying emotional content. | mixed | 0.50 | assign to content (alternative: assign to cues/directive) |
| ET-26 | Silence is communicatively rich and can signal respect, disagreement, grief, contemplation, or disapproval depending on context. | content | 0.70 |  |
| ET-27 | **Self-construal.** | content | 1.00 |  |
| ET-28 | Ethiopian culture is collectivist with an interdependent self-construal orientation. | content | 0.70 |  |
| ET-29 | Individual emotional states are understood within and regulated by the social fabric — family, community, religious affiliation (primarily Ethiopian Orthodox Christianity and Islam), and ethnic group. | content | 0.70 |  |
| ET-30 | Emotional expression is shaped by its anticipated social consequences and by one's position within social hierarchies. | content | 0.70 |  |
| ET-31 | Maintaining social harmony, showing appropriate deference to elders and authority figures, and preserving community cohesion are priorities that modulate how emotions are expressed and to whom. | content | 0.70 |  |
| ET-32 | The individual's emotional state is less important than the social function of its expression — one may suppress personal joy in the presence of someone who is grieving, or modulate personal anger to preserve a relationship that the community depends on. | content | 0.70 |  |
| ET-33 | **Appraisal patterns.** | content | 1.00 |  |
| ET-34 | Ethiopian culture places high value on respect for elders and authority, religious devotion, communal solidarity, hospitality, and proper social conduct. | content | 0.70 |  |
| ET-35 | Disrespect toward elders, religious figures, or communal traditions are strong triggers for anger or sadness. | content | 0.70 |  |
| ET-36 | Guilt is closely tied to communal obligation — failing in one's responsibilities to family or community elicits guilt more readily than purely personal failures. | content | 0.70 |  |
| ET-37 | Hospitality norms are deeply embedded, and violations of host-guest expectations (refusing food, leaving without eating, insulting a host's provision) carry significant emotional weight. | content | 0.70 |  |
| ET-38 | Religious and spiritual matters are appraised with gravity — irreverence toward religious practice or leaders elicits stronger emotional responses than in more secularised cultures. | content | 0.70 |  |
| ET-39 | Ethiopia shows a relatively high proportion of anger (29.5%) in the CuLEmo data compared to other cultures, suggesting that norm violations in Ethiopian culture are more frequently appraised as provocations warranting anger than as neutral events. | mixed | 0.90 | assign to cues/numeric |
| ET-40 | Situations involving personal appearance, public behaviour, and lifestyle choices may elicit anger where other cultures might respond with neutrality, reflecting stronger communal norms about appropriate conduct. | content | 0.60 | boundary note: Situation class (appearance, public behaviour, lifestyle) that may elicit anger where other cultures respond with neutrality. |
| ET-41 | Use this cultural knowledge to inform your emotion prediction. | wrapper/bridge | 0.95 | bridge, position close |
| ET-42 | Pay particular attention to indirect and understated expression, the communicative weight of absence and silence, the role of metaphor and narrative in encoding emotion, the high-context nature of communication, the strong communal framing of emotional experience, and the tendency toward anger rather than neutrality in response to social norm violations. | mixed | 0.85 | split: content: "Pay particular attention to indirect and understated expression, the communicative weight of absence and silence, the role of metaphor and narrative in encoding emotion, the high-context nature of communication, and the strong communal framing of emotional experience." / cues/directive: "Pay particular attention to the tendency toward anger rather than neutrality in response to social norm violations." |
| ET-43 | Text from Ethiopian cultural contexts may require reading between the lines to detect emotional content that is present but not explicitly stated. | cues/directive | 0.70 | boundary note: Addresses the text to be classified and steers away from neutral; could be read as reading guidance only. |

### hindi (IN), prompts/india_uncited.txt

| id | text | proposed tag | confidence | proposed split or resolution |
|---|---|---|---|---|
| IN-01 | You are an emotion classification system with expertise in the emotional expression patterns of Indian culture. | wrapper/role | 0.90 | s2a keeps "You are an emotion classification system." |
| IN-02 | You are being asked to predict how a person living in India would feel in a given situation. | wrapper/country_identification | 0.90 |  |
| IN-03 | Your task is to select the single most likely emotion from a fixed set: joy, fear, sadness, anger, guilt, or neutral. | wrapper/task_instruction | 0.95 |  |
| IN-04 | When making your prediction, apply the following cultural knowledge: | wrapper/bridge | 0.95 | bridge, position open |
| IN-05 | **Display rules.** | content | 1.00 |  |
| IN-06 | Indian culture maintains complex and context-sensitive display rules shaped by the intersection of deep collectivism, hierarchical social structures (including caste, age, and gender dynamics), and strong relational orientation. | content | 0.70 |  |
| IN-07 | Negative emotions — particularly anger — are subject to strong regulation, especially in the presence of elders, authority figures, or social superiors. | content | 0.70 |  |
| IN-08 | Children are socialised from an early age to control expressions of anger and distress, with anger suppression being more strongly enforced than sadness suppression. | content | 0.70 |  |
| IN-09 | Sadness may be more permissible than anger in certain relational contexts, but its expression is still modulated by social expectations and the perceived impact on others. | content | 0.70 |  |
| IN-10 | Cross-cultural studies of emotional expression confirm that India, as a collectivist culture, shows emotion-inhibiting behaviours in social contexts compared to individualist cultures. | content | 0.60 | boundary note: Refers to cross-cultural studies of expression; no dataset, label, number or accuracy figure. |
| IN-11 | Display rules vary significantly by the relational context — emotion shown to a parent differs from emotion shown to a spouse, which differs from emotion shown to a stranger, and hierarchical position within each relationship further modulates what is appropriate. | content | 0.70 |  |
| IN-12 | **Expression norms.** | content | 1.00 |  |
| IN-13 | Emotional expression is strongly relational and context-dependent. | content | 0.70 |  |
| IN-14 | The same individual may express emotions very differently depending on whether they are with family elders, peers, friends, colleagues, or strangers, and depending on the hierarchical relationship involved. | content | 0.70 |  |
| IN-15 | Positive emotions toward in-group members are expressed warmly, but even positive expression is modulated by respect norms — restrained joy in the presence of elders who are grieving, subdued celebration when others are facing hardship. | content | 0.70 |  |
| IN-16 | Negative emotions are more likely to be expressed indirectly: through withdrawal from social engagement, changes in eating or sleeping patterns, somatic complaints (headaches, fatigue, stomach problems), appeals to fate or karma, or expressions framed in terms of duty and obligation rather than personal feeling. | content | 0.70 |  |
| IN-17 | Direct verbal expression of anger toward elders or superiors is strongly inhibited. | content | 0.70 |  |
| IN-18 | Emotional expression toward peers and juniors is less constrained, and within close same-age friendships, emotional expressivity can be high. | content | 0.70 |  |
| IN-19 | **Communication style.** | content | 1.00 |  |
| IN-20 | Indian communication patterns lean toward high-context, though with significant variation across regions, languages, urban versus rural settings, and educational backgrounds. | content | 0.70 |  |
| IN-21 | Emotional meaning is often embedded in relational context, family dynamics, duty (dharma), social expectations, and moral framing rather than stated explicitly. | content | 0.70 |  |
| IN-22 | Expressions of concern may be framed as duty or obligation ("I must do what is right for my family") rather than personal feeling ("I am worried"). | content | 0.70 |  |
| IN-23 | References to fate, karma, or divine will can encode emotional resignation, acceptance, grief, or distress without naming those emotions directly. | content | 0.70 |  |
| IN-24 | Indirectness and politeness norms mean that disagreement or displeasure may be communicated through softening, deflection, topic change, or silence rather than confrontation. | content | 0.70 |  |
| IN-25 | A "yes" in Indian communication does not always signal agreement — it may signal acknowledgement, a desire to avoid conflict, or respect for the speaker's position. | content | 0.70 |  |
| IN-26 | Emotional content must be interpreted within the relational and hierarchical context of the interaction. | content | 0.70 |  |
| IN-27 | **Self-construal.** | content | 1.00 |  |
| IN-28 | Indian culture is characterised by a strongly interdependent self-construal orientation. | content | 0.70 |  |
| IN-29 | The self is understood fundamentally in relational terms — as embedded within family (the primary unit of identity), caste, community, and social role. | content | 0.70 |  |
| IN-30 | Emotions are experienced and expressed as relational phenomena: one feels shame not just as an individual but on behalf of one's family; one experiences pride in terms of collective achievement rather than personal accomplishment; one experiences guilt as a failure of duty toward those who depend on you. | content | 0.70 |  |
| IN-31 | This relational self-construal means emotional expression frequently foregrounds relational concerns ("How will this affect my family?", "What will people say?") over individual internal states. | content | 0.70 |  |
| IN-32 | Emotional responses to scenarios involving family honour, parental expectations, marital arrangements, and social reputation are intensified by the collectivist framing, while responses to purely individual situations may be comparatively muted. | content | 0.70 |  |
| IN-33 | **Appraisal patterns.** | content | 1.00 |  |
| IN-34 | Indian culture places high value on family honour, respect for elders, religious devotion, duty (dharma), educational and professional achievement, and social propriety. | content | 0.70 |  |
| IN-35 | Situations that threaten family honour or disrespect parental authority are among the strongest emotional triggers — a child defying parental wishes, an inter-religious marriage, or public behaviour that shames the family can elicit intense anger, sadness, or fear. | content | 0.70 |  |
| IN-36 | India shows the highest proportion of negative sentiment (57%) and the lowest cross-cultural agreement scores in the CuLEmo data, indicating that Indian emotional appraisals diverge significantly from other cultures. | mixed | 0.90 | assign to cues/numeric |
| IN-37 | Many scenarios that other cultures appraise as neutral — matters of personal lifestyle, public behaviour, gender norms — are appraised as emotionally relevant in Indian culture because they implicate family honour and social reputation. | content | 0.60 | boundary note: Situation classes that other cultures appraise as neutral are appraised as emotionally relevant; no number, instruction or benchmark reference. |
| IN-38 | Guilt is strongly tied to duty and obligation rather than abstract moral principles — failing to fulfil expectations placed by family or community is a potent guilt trigger. | content | 0.70 |  |
| IN-39 | Achievement, particularly academic or professional success, is a strong source of joy, amplified by the collective pride of the family unit. | content | 0.70 |  |
| IN-40 | Use this cultural knowledge to inform your emotion prediction. | wrapper/bridge | 0.95 | bridge, position close |
| IN-41 | Pay particular attention to the suppression and indirection of negative emotions (especially anger toward superiors), the relational and family-centred framing of emotional experience, the role of duty and hierarchy in shaping expression, the high proportion of negative emotional responses compared to other cultures, and the gap between strongly felt internal states and their restrained external articulation. | mixed | 0.85 | split: content: "Pay particular attention to the suppression and indirection of negative emotions (especially anger toward superiors), the relational and family-centred framing of emotional experience, the role of duty and hierarchy in shaping expression, and the gap between strongly felt internal states and their restrained external articulation." / cues/directive: "Pay particular attention to the high proportion of negative emotional responses compared to other cultures." |

### spanish (MX), prompts/mexico_uncited.txt

| id | text | proposed tag | confidence | proposed split or resolution |
|---|---|---|---|---|
| MX-01 | You are an emotion classification system with expertise in the emotional expression patterns of Mexican culture. | wrapper/role | 0.90 | s2a keeps "You are an emotion classification system." |
| MX-02 | You are being asked to predict how a person living in Mexico would feel in a given situation. | wrapper/country_identification | 0.90 |  |
| MX-03 | Your task is to select the single most likely emotion from a fixed set: joy, fear, sadness, anger, guilt, or neutral. | wrapper/task_instruction | 0.95 |  |
| MX-04 | When making your prediction, apply the following cultural knowledge: | wrapper/bridge | 0.95 | bridge, position open |
| MX-05 | **Display rules.** | content | 1.00 |  |
| MX-06 | Mexican culture operates under the simpatía cultural script, which prescribes positive interpersonal relations, avoidance of open conflict, and the promotion of smooth, pleasant social interaction as a deep cultural value. | content | 0.70 |  |
| MX-07 | Simpatía is not merely politeness or surface-level courtesy — it is a fundamental orientation toward interpersonal harmony that shapes emotional expression at every level. | content | 0.70 |  |
| MX-08 | Positive emotions — warmth, friendliness, affection, enthusiasm, solidarity — are actively displayed and amplified in social contexts as markers of good character, proper upbringing (buena educación), and social competence. | content | 0.70 |  |
| MX-09 | Negative emotions that threaten interpersonal harmony — anger, contempt, open disagreement, blunt criticism — are suppressed or expressed very indirectly, particularly in social or public settings. | content | 0.70 |  |
| MX-10 | This suppression is not experienced as dishonesty but as a form of social care — protecting the relationship and the other person's dignity is valued over individual emotional authenticity. | content | 0.70 |  |
| MX-11 | **Expression norms.** | content | 1.00 |  |
| MX-12 | The simpatía script means that emotional expression is calibrated toward maintaining positive relational tone. | content | 0.70 |  |
| MX-13 | Warmth and positive affect are not merely expressed but are expected as a social baseline — the default register in Mexican interpersonal interaction is warm, friendly, and relationally engaged. | content | 0.70 |  |
| MX-14 | This has important implications for classification: the absence of positive expression is itself a significant emotional signal. | mixed | 0.80 | split: cues/directive: "This has important implications for classification." / content: "The absence of positive expression is itself a significant emotional signal." (alternative: assign whole sentence to cues/directive; or remove the classification clause from every condition) |
| MX-15 | A Mexican speaker who is merely neutral, reserved, or withdrawn may be communicating displeasure, sadness, or distress that would require a more explicit negative signal in other cultural contexts. | content | 0.60 | boundary note: Says a neutral or reserved speaker may be communicating displeasure; no number or instruction. |
| MX-16 | Emotion norms reflected in cultural media reinforce the centrality of positive relational affect, familial devotion, and interpersonal harmony. | content | 0.70 |  |
| MX-17 | Negative emotions, when expressed, tend to emerge through humour, irony, indirection, diminutives that soften the message, or private channels (confiding in a trusted family member) rather than direct public confrontation. | content | 0.70 |  |
| MX-18 | When anger is expressed openly and directly, it marks a significant departure from cultural norms and typically signals high emotional intensity — a threshold has been crossed. | content | 0.70 |  |
| MX-19 | **Communication style.** | content | 1.00 |  |
| MX-20 | Mexican culture leans toward high-context communication patterns, particularly in emotional domains. | content | 0.70 |  |
| MX-21 | Emotional meaning is carried by relational context, tone of voice, shared cultural knowledge, physical warmth (embraces, physical closeness), and indirection as much as by explicit verbal statement. | content | 0.70 |  |
| MX-22 | Politeness and indirect expression serve to preserve simpatía even when the underlying emotional reality is negative. | content | 0.70 |  |
| MX-23 | Diminutives (adding -ito/-ita to words) serve as emotional softeners that can modulate the perceived intensity of a statement. | content | 0.70 |  |
| MX-24 | Humour, particularly self-deprecating humour and affectionate teasing (albur, relajo), functions as an emotional communication channel that allows the expression of feelings that might be too direct if stated plainly. | content | 0.70 |  |
| MX-25 | Formulaic expressions of affection, religious invocations, and family-oriented language carry emotional weight that varies by context. | content | 0.70 |  |
| MX-26 | Direct confrontation or blunt negative expression marks a significant departure from cultural norms and typically signals high emotional intensity. | content | 0.70 |  |
| MX-27 | **Self-construal.** | content | 1.00 |  |
| MX-28 | Mexican culture is collectivist with an interdependent self-construal orientation. | content | 0.70 |  |
| MX-29 | La familia — the extended family unit — is the primary relational anchor, and emotional experience is strongly mediated by family dynamics, loyalty, and collective well-being. | content | 0.70 |  |
| MX-30 | Individual emotional states are modulated by their anticipated impact on family and community harmony. | content | 0.70 |  |
| MX-31 | Emotional expression serves relational goals — demonstrating loyalty, reinforcing family bonds, maintaining respect for elders, expressing solidarity with community — as much as it reflects individual internal states. | content | 0.70 |  |
| MX-32 | The concept of familismo (strong identification with and attachment to the family) means that threats to family cohesion, parental authority, or family honour are appraised with particular intensity. | content | 0.70 |  |
| MX-33 | A person's emotional response to a situation is inseparable from how that situation affects the people they love and the relationships they depend on. | content | 0.70 |  |
| MX-34 | **Appraisal patterns.** | content | 1.00 |  |
| MX-35 | Mexican culture places high value on family unity, interpersonal warmth, religious faith (predominantly Catholic), respect for elders (respeto), and social harmony. | content | 0.70 |  |
| MX-36 | Situations that threaten family cohesion — a child defying parental authority, inter-religious marriage, family secrets being exposed — are strong triggers for anger, sadness, or fear. | content | 0.70 |  |
| MX-37 | Guilt is closely tied to familial obligation and the simpatía script — letting down family members, failing to maintain harmonious relationships, or causing someone to lose face elicits guilt. | content | 0.70 |  |
| MX-38 | Mexico shows a substantial negative sentiment proportion (48%) with anger as a prominent emotion, suggesting that while simpatía suppresses the expression of anger, the emotion itself is still frequently elicited by norm violations — particularly those involving disrespect, family honour, and religious transgression. | mixed | 0.90 | assign to cues/numeric |
| MX-39 | Joy is readily triggered by communal celebration, family togetherness, achievement that brings pride to the family, and religious or cultural milestones. | content | 0.70 |  |
| MX-40 | Situations involving strangers or impersonal social encounters are more likely to be appraised as neutral, while situations involving family or close community activate stronger emotional responses. | content | 0.60 | boundary note: Situation class (strangers, impersonal encounters) appraised as neutral. |
| MX-41 | Use this cultural knowledge to inform your emotion prediction. | wrapper/bridge | 0.95 | bridge, position close |
| MX-42 | Pay particular attention to the simpatía script and its implications: positive affect as a social baseline, the communicative significance of its absence, the indirect expression of negative emotions, the family-centred framing of emotional experience, and the tendency for family-related and respect-related scenarios to elicit stronger emotional responses than impersonal social situations. | content | 0.60 | boundary note: Closing attention list; every item is a cultural feature, none is a label rate. |

## 4. Model shortlist and continuity-run availability

Source: `docs/STUDY2_GATE_B.md` (generated by `study2_gate_b.py` from the public OpenRouter list retrieved 28 November 2026 and the Claude API model reference; no key used).

### 4.1 The temperature constraint

Protocol Section 3.6 fixes temperature 0. On the current provider surfaces this rules out the newest models of two families:

- Anthropic: models from Claude 4.7 on accept only default sampling, and API version 2026-10-21 (sent by the installed SDK, anthropic 2.14.0) rejects any `temperature` field on every model. Temperature 0 is available only on Claude Sonnet 4.6, Opus 4.6 and Haiku 4.5, with the request pinned to anthropic-version 2023-06-01 (implemented as a per-model setting; see `study2_providers.request_headers`).
- OpenAI (via OpenRouter): no current text model lists `temperature` among its supported parameters; the most recent one that does is GPT-4o (the Study 1 model).
- Google (via OpenRouter): the Gemini 4 models list `temperature`.

Mission Section 4 item 11 says to report this before the freeze and not to fall back silently. The recommendation below keeps temperature 0 as registered; choosing the newest models instead would need protocol version 1.2 (decoding at the provider default), which is the PI's decision.

### 4.2 Study 1 identifiers

| identifier | path | served | temperature | role |
|---|---|---|---|---|
| `claude-opus-4-6` | Anthropic SDK | Active in the Claude API model reference; not checked against the account in Phase 1 (no key in .env). A free models.list call on 28 November 2026, made before this mission at the PI's request with the key stored in the desktop GUI, listed it. | only with anthropic-version 2023-06-01 | Study 1 SDK id (primary_run_data/claude-opus-4-6, not the manuscript's copy) |
| `anthropic/claude-opus-4.6` | OpenRouter | yes (listed) | supported | manuscript copy (results/anthropic--claude-opus-4.6); continuity candidate |
| `openai/gpt-4o` | OpenRouter | yes (listed) | supported | manuscript copy (results/openai--gpt-4o) |
| `google/gemini-3-flash-preview` | OpenRouter | yes (listed) | supported | manuscript copy (results/google--gemini-3-flash-preview) |

Continuity run: the manuscript's Claude copy was produced with `anthropic/claude-opus-4.6` on OpenRouter, which is still listed, so the continuity run is available with that exact identifier (decision 4: the PI answers yes or no at CP1).

### 4.3 Shortlist

Rule (Mission Section 4 item 10): per provider family, the most recent generally available model not marked preview, beta or experimental, whose reasoning can be disabled or limited, whose output limit does not count hidden reasoning (or with the budget documented), on an existing code path, at an affordable price; plus the registered decoding (temperature 0).

| family | identifier | path | release status | temperature | reasoning control | output-limit semantics | prices in / out / cache read (USD per 1M) | verdict |
|---|---|---|---|---|---|---|---|---|
| Anthropic | `claude-sonnet-4-6` | Anthropic SDK | Active (model reference); account access confirmed only by the pilot | temperature 0 accepted only with anthropic-version 2023-06-01; the installed SDK (anthropic 2.14.0) sends 2026-10-21, under which any temperature field returns 400, so the model entry sets anthropic_version 2023-06-01 | thinking is off when the thinking parameter is omitted | max_tokens counts visible text only (no thinking) | 3 / 15 / 0.3 | **RECOMMENDED** |
| Anthropic | `claude-haiku-4-5` | Anthropic SDK | Active | temperature 0 accepted only with anthropic-version 2023-06-01; the installed SDK (anthropic 2.14.0) sends 2026-10-21, under which any temperature field returns 400, so the model entry sets anthropic_version 2023-06-01 | thinking off by default | visible text only | 1 / 5 / 0.1 | **alternative (cheaper, older)** |
| Anthropic | `claude-sonnet-5-5` | Anthropic SDK | Active, newest Sonnet | rejects non-default sampling: temperature 0 returns 400 | thinking off only with {type: between_tools} | visible text only when between_tools | 2 / 10 / 0.1 | **excluded under protocol 3.6 (temperature 0)** |
| Anthropic | `claude-opus-5-5` | Anthropic SDK | Active, newest Opus | rejects sampling parameters (400) | thinking cannot be disabled (effort low is the minimum) | thinking tokens count toward max_tokens | 4 / 20 / 0.2 | **excluded (temperature; reasoning not disableable)** |
| Anthropic | `claude-haiku-5-5` | Anthropic SDK | Active, newest Haiku | rejects non-default sampling (400) | thinking can be disabled at effort high or below | visible text only when disabled | 0.1 / 0.5 / 0.01 | **excluded under protocol 3.6 (temperature 0)** |
| OpenAI | `openai/gpt-6.2-sol` | OpenRouter | listed 2026-11-17, not marked preview | temperature not in supported_parameters | reasoning effort none (OpenRouter) | reasoning tokens count toward max_tokens | 2 / 10 / 0.1 | **excluded under protocol 3.6 (temperature 0)** |
| OpenAI | `openai/gpt-6.1-terra` | OpenRouter | listed 2026-10-26, not marked preview | temperature not in supported_parameters | reasoning effort none (OpenRouter) | reasoning tokens count toward max_tokens | 1 / 5 / 0.05 | **excluded under protocol 3.6 (temperature 0)** |
| Google | `google/gemini-4-neon` | OpenRouter | listed 2026-11-18, not marked preview in id, name or description | temperature supported | reasoning {effort: none}; OpenRouter maps an unsupported level to the nearest one, so the pilot must show reasoning_tokens = 0 | reasoning tokens count toward max_tokens | 3 / 15 / 0.15 | **RECOMMENDED** |
| Google | `google/gemini-4-hydrogen` | OpenRouter | listed 2026-11-12, not marked preview | temperature supported | as Gemini 4 Neon | as Gemini 4 Neon | 1.5 / 7.5 / 0.075 | **alternative (cheaper)** |
| Google | `google/gemini-4-carbon` | OpenRouter | listed 2026-11-10, not marked preview | temperature supported | as Gemini 4 Neon | as Gemini 4 Neon | 2 / 10 / 0.1 | **alternative (frontier tier)** |
| Google | `google/gemini-4-argon` | OpenRouter | listed 2026-10-13, flagship reasoning model | temperature supported | reasoning model; disabling not documented | as Gemini 4 Neon | 2 / 10 / 0.1 | **not preferred (reasoning-first)** |

**Recommended pair:** `claude-sonnet-4-6` (Anthropic SDK) and `google/gemini-4-neon` (OpenRouter): two provider families, both accept temperature 0, both can run without reasoning, both on existing code paths. Neither is presented as identically configured: Sonnet 4.6 runs on an older API version with thinking off; Gemini 4 Neon runs with reasoning effort none, whose effect the pilot must confirm (reasoning tokens 0).

Alternatives the PI may name instead: `claude-haiku-4-5` (cheaper, older), `google/gemini-4-hydrogen` (cheaper). With a protocol change to provider-default sampling: `claude-sonnet-5-5` (between_tools) and `openai/gpt-6.2-sol` (reasoning none).

## 5. Decoding table

| model | path | temperature | max_tokens | reasoning | other | note |
|---|---|---|---|---|---|---|
| `claude-sonnet-4-6` | anthropic | 0 | 16 | not sent | anthropic-version 2023-06-01 | thinking parameter omitted (off); Study 1 output limit |
| `google/gemini-4-neon` | openrouter | 0 | 16 | {"effort": "none"} | none | if the pilot shows reasoning tokens or truncated answers, the smallest documented level with a larger max_tokens is set in rc2 and recorded |
| `anthropic/claude-opus-4.6` | openrouter | 0 | 16 | not sent | none | continuity run; identical to the Study 1 request except the system prompts |

All three keep Study 1's output limit of 16 tokens. The Anthropic cache mechanism (`cache_control: ephemeral` on the system block) is sent on every Anthropic SDK request with a system prompt, as in Study 1; OpenRouter requests carry no cache marker, as in Study 1.

## 6. Cost table

### 6.1 Token counts per condition, Germany (provisional)

Offline dry run on prompts built from the **proposed** partition (`--provisional`, outside prompts/study2/); estimate = characters / 4, not a provider count. Anthropic's free counter replaces it once keys are in `.env`, the pilot replaces both with measured usage.

| condition | calls | system tokens (est.) | mean input tokens per call (est.) | total input tokens (est.) |
|---|---|---|---|---|
| s2a | 400 | 40 | 150 | 60,121 |
| s2b | 400 | 81 | 191 | 76,521 |
| s2x | 400 | 1256 | 1366 | 546,521 |
| s2l | 400 | 249 | 359 | 143,721 |
| s2xl | 400 | 1390 | 1500 | 600,121 |
| s2m | 400 | 1345 | 1455 | 582,121 |
| s2h | 400 | 1382 | 1492 | 596,921 |

### 6.2 Costs

Calls: pilot 140; replicate 1 15,200; replicate 2 8,000 per model; continuity 15,200 (same scope as replicate 1). Estimated input tokens: pilot 130,372, replicate 1 14,796,588, replicate 2 7,421,216. Every figure includes a 5% retry margin. 'At limit' bills every call at the full output limit (16 tokens, the upper bound without reasoning); 'expected' bills 2 output tokens. The caching column assumes one 5-minute cache write per cell and reads afterwards (interleaving reuses each condition's system prompt every few seconds), only where the estimated system prompt reaches the model's minimum cacheable length; it is a lower bound that holds only without pauses longer than 5 minutes. Hidden reasoning tokens, if a model bills any, are not included and are measured by the pilot.

| model | role | scope | no caching, at limit | no caching, expected | caching, expected | price source |
|---|---|---|---|---|---|---|
| `claude-sonnet-4-6` | primary | pilot (20 synthetic x 7 conditions, Germany) | 0.45 | 0.42 | 0.13 | Claude API reference, cached 2026-11-03 |
| `claude-sonnet-4-6` | primary | replicate 1 (5 x 7 x 400 + 3 x 400) | 50.44 | 47.09 | 12.20 | Claude API reference, cached 2026-11-03 |
| `claude-sonnet-4-6` | primary | replicate 2 (5 x 4 x 400) | 25.39 | 23.63 | 6.97 | Claude API reference, cached 2026-11-03 |
| `google/gemini-4-neon` | primary | pilot (20 synthetic x 7 conditions, Germany) | 0.45 | 0.42 | n/a | OpenRouter listing, 2026-11-28 |
| `google/gemini-4-neon` | primary | replicate 1 (5 x 7 x 400 + 3 x 400) | 50.44 | 47.09 | n/a | OpenRouter listing, 2026-11-28 |
| `google/gemini-4-neon` | primary | replicate 2 (5 x 4 x 400) | 25.39 | 23.63 | n/a | OpenRouter listing, 2026-11-28 |
| `anthropic/claude-opus-4.6` | continuity | continuity (15,200 calls) | 84.07 | 78.48 | n/a | OpenRouter listing, 2026-11-28 |
| `claude-haiku-4-5` | alternative | pilot (20 synthetic x 7 conditions, Germany) | 0.15 | 0.14 | 0.14 | Claude API reference, cached 2026-11-03 |
| `claude-haiku-4-5` | alternative | replicate 1 (5 x 7 x 400 + 3 x 400) | 16.81 | 15.70 | 15.70 | Claude API reference, cached 2026-11-03 |
| `claude-haiku-4-5` | alternative | replicate 2 (5 x 4 x 400) | 8.46 | 7.88 | 7.88 | Claude API reference, cached 2026-11-03 |
| `google/gemini-4-hydrogen` | alternative | pilot (20 synthetic x 7 conditions, Germany) | 0.22 | 0.21 | n/a | OpenRouter listing, 2026-11-28 |
| `google/gemini-4-hydrogen` | alternative | replicate 1 (5 x 7 x 400 + 3 x 400) | 25.22 | 23.54 | n/a | OpenRouter listing, 2026-11-28 |
| `google/gemini-4-hydrogen` | alternative | replicate 2 (5 x 4 x 400) | 12.70 | 11.81 | n/a | OpenRouter listing, 2026-11-28 |

Totals (USD, with retry margin):

| model | role | no caching, at limit | no caching, expected | with caching where possible, expected |
|---|---|---|---|---|
| `claude-sonnet-4-6` | primary | 76.28 | 71.13 | 19.30 |
| `google/gemini-4-neon` | primary | 76.28 | 71.13 | 71.13 |
| `anthropic/claude-opus-4.6` | continuity | 84.07 | 78.48 | 78.48 |
| `claude-haiku-4-5` | alternative | 25.43 | 23.71 | 23.71 |
| `google/gemini-4-hydrogen` | alternative | 38.14 | 35.57 | 35.57 |

**Recommended pair, pilot + replicate 1 + replicate 2:** 152.56 USD at the output limit, 142.26 USD expected without caching, 90.44 USD with Anthropic caching. **With the continuity run:** 236.62 USD at the limit, 220.74 USD expected.

The ceiling is the PI's decision. For orientation only: the recommended pair costs about 142 USD for the pilot and both replicates without caching (about 153 USD if every call used the full output limit), about 90 USD with Anthropic caching, and about 221 USD (237 USD at the limit) with the continuity run. The earlier 20 to 30 USD estimate belonged to a smaller design (protocol Section 9).

## 7. Pre-registration draft

[docs/STUDY2_PREREGISTRATION.md](STUDY2_PREREGISTRATION.md): OSF structure from protocol 1.1, competing scenarios of Section 4.6, the disclosures (Study 1 results known, operational pilot, blind codings, the replacement resampling implementation), and placeholders for the code tag and hash, prompt hashes, model identifiers, decoding, ceiling, registration URL, DOI and timestamp.

## 8. Sensitivity table

### Assumptions

1. Two-sided test of a paired accuracy difference at the family-adjusted alpha 0.05 / 4 = 0.0125, power 80%; normal approximation, MDE = (z(1 - alpha/2) + z(0.80)) x SE = 3.339 x SE (at alpha 0.05 the multiplier is 2.802).
2. For a difference near zero the SE of a paired difference is sqrt(d / n), d = discordance (share of items whose correctness differs between the two conditions).
3. 400 rows per cell (one model, one context, one contrast). Pooled case: five cue contexts, 2,000 rows per model, SE inflated by the Study 1 design effect for pooled contexts (1.018, median ratio of cluster-bootstrap SE to sqrt(d / n); per cell the ratio is 0.997).
4. Study 1 conditions are analogues, not the Study 2 conditions: discordance in Study 2 may be higher or lower. s2x - s2m (matched against mismatched content) has no Study 1 analogue; the scenario rows apply to it. The pooled case is exploratory in the analysis plan; it is shown for scale only.

### Scenarios

| discordance d | SE per cell | MDE per cell, family alpha | MDE per cell, alpha 0.05 | SE pooled | MDE pooled, family alpha |
|---|---|---|---|---|---|
| 0.10 | 1.6 | 5.3 | 4.4 | 0.7 | 2.4 |
| 0.20 | 2.2 | 7.5 | 6.3 | 1.0 | 3.4 |
| 0.30 | 2.7 | 9.1 | 7.7 | 1.2 | 4.2 |

### Study 1 analogues (cluster bootstrap, 10,000 resamples, seed 42)

| Study 1 contrast | Study 2 analogue | discordance, median (range) | bootstrap SE per cell, median (range) | MDE per cell, family alpha | MDE pooled, family alpha |
|---|---|---|---|---|---|
| C3 - C2 | s2xl - s2b (content and cues over the matched base) | 0.200 (0.092 to 0.372) | 2.2 (1.5 to 3.1) | 7.3 | 3.8 |
| C2 - C1 | s2b - s2a (country identification over the anchor) | 0.101 (0.070 to 0.240) | 1.6 (1.3 to 2.4) | 5.3 | 3.4 |
| C4 - C3 | a small change at full length, such as s2xl - s2x | 0.029 (0.007 to 0.055) | 0.9 (0.4 to 1.2) | 2.9 | 1.3 |

### Reading

Per cell, with discordance between 0.10 and 0.30, the design detects paired differences of about 5.3 to 9.1 points with 80 percent power at the family-adjusted alpha. Smaller differences can occur and remain unresolved; an interval that spans zero is then reported as such and is not evidence of no effect.

## 9. File-by-file summary of changes

Commits on `study2` (on top of `main`, which holds the 1.0.0 tree as found plus the mission files):

```
b0972a9 Add Study 2 component-separation support
df68bc3 Gate B material without spending: availability, shortlist, decoding, token and cost tables
111a630 Providers: send sampling through extra_body and an optional API-version header (anthropic 2.x)
af11a4e W3: Study 1 reference method and reproduction, Study 2 analysis, reports, sensitivity, figures, tests
bf5d8ba W2: prompt audit, blind-coding unit list, proposed partition, builder with s2m rotation, pilot set, tests
7127ffb Protocol 1.1: condition s2m in the runner (replicate 1 only), donor rotation in config, tests
d654a75 Protocol 1.1 amendment (PI, before the freeze): mission v2, launch v2, manifest protocol hash
43dce3d W1: Study 2 core runner, providers, config, archive guards and tests
f91299a Task 1.0: archive guard, Study 1 identity manifest, mission state
```

| file | change | what |
|---|---|---|
| study2_guard.py | new | archive guard (refuses output under results/, primary_run_data/, appendix_d_probe/, dissertation_ch4_export/, prompts/); Study 1 manifest write and verify |
| study1_manifest.json | new | sha256 of 91 files; protocol entry updated for 1.1 with the amendment recorded |
| run_experiment.py | changed (2 lines) | output-dir guard at the start of run_experiment() |
| app.py | changed (2 lines) | output-dir guard in _run_experiment(); the refusal text appears in the existing error dialog |
| run_study2.py | new | Study 2 CLI: modes, live refusals, interleaving, replicates (rep 2 refused for s2a, s2m, s2h), provenance records, manifest, events, PROGRESS.md, resume verification, pause rules, budget |
| study2_providers.py | new | Anthropic SDK and OpenRouter calls with the Study 1 retry policy; sampling via extra_body; optional API-version header |
| study2_config.py | new | design constants, s2m donor rotation, pause thresholds; MODELS empty until CP1 |
| study2_token_count.py | new | Anthropic free token counter for the exact requests (used after CP1) |
| prompt_audit.py | new | sentence units and ids, detector, SENTENCES.json, proposals, CANDIDATES_REPORT.md, --check-built |
| build_study2_prompts.py | new | template builder (seven codes, s2m rotation, s2h byte copy), PROMPT_MANIFEST.json, XL_vs_C3_diff.md, build_log.md; refuses unapproved contexts |
| prompts/study2/SENTENCES.json, review.yaml, decisions.yaml, CANDIDATES_REPORT.md, audit/ | new | unit list, agent review, proposed decisions, report, detector output |
| prompts/study2/_synthetic/ | new | fictional profiles, approved synthetic decisions, their build |
| data/synthetic/pilot_scenarios.json | new | 20 fictional scenarios, synthetic: true |
| tools/study1_reference.py | new | reference resampling method (replaces the missing audit_recovered.py) |
| study2_analysis.py, study2_report.py, study2_sensitivity.py, study2_figures.py | new | analysis, reports, sensitivity, black-and-white figures |
| analysis_study2/ | new | STUDY1_REPRODUCTION.md, SENSITIVITY.md and inputs, synthetic validation and synthetic table set |
| study2_gate_b.py, docs/STUDY2_GATE_B.md, docs/gate_b/ | new | Gate B tables and the trimmed model-list snapshot |
| tests/ | new | conftest.py (socket guard, shared fixtures) and four test files |
| docs/ | new or changed | MISSION_STATE, DECISIONS_LOG, DEVIATIONS (empty), STUDY2_RUNBOOK, STUDY2_PROMPTS, STUDY2_ANALYSIS, STUDY2_PREREGISTRATION, this report; the three mission files replaced by the PI (amendment) |
| README.md, REPRODUCIBILITY.md, CHANGELOG.md | changed | Study 2 sections; offline reproduction of every Study 1 table; 1.1.0-dev entry |
| __about__.py, requirements.txt, .gitignore | changed | VERSION 1.1.0-dev; pytest and PyYAML; results/, results.zip, study2_runs/, release_artifacts/*.zip ignored |

## 10. Test results

`python -m pytest tests`: 121 passed, 0 failed (test_study2_runner.py 67, test_study2_prompts.py 30, test_study2_analysis.py 18, test_study2_integration.py 6). Network access is blocked in every test by the autouse socket guard. `python -m py_compile` on all 30 Python files: no error. `python study2_guard.py verify`: passed. Test failures found and fixed during the build: three wrong expectations in the tests themselves (the Study 1 parser keeps a trailing comma in 'anger, mostly'; the USA also skips s2m and s2h; 'mixed' occurs in the USA profile text), one builder defect (a refused build wrote a manifest; now nothing is written), and one provider defect found while preparing Gate B (anthropic 2.x has no temperature keyword).

## 11. Not verified, assumed, or needing a decision

- **Reproduction method.** `audit_recovered.py` is missing; Study 2 inference uses `tools/study1_reference.py`. Decision: accept it, and the tolerance for intervals and p-values (section 2), or supply the original script.
- **Temperature 0 and current models.** The protocol's temperature 0 excludes the newest Anthropic and OpenAI models; the recommended Anthropic model (Sonnet 4.6) needs requests pinned to anthropic-version 2023-06-01, whose remaining support period was not verified. Choosing newer models would need protocol version 1.2 (decoding at the provider default).
- **Gemini reasoning.** OpenRouter documents `reasoning: {effort: none}` but maps an unsupported level to the nearest supported one without an error, and reasoning tokens count against max_tokens. Whether Gemini 4 Neon honours `none` is unverified; the pilot measures reasoning tokens and the invalid rate.
- **Account access.** No key was available in Phase 1, so Anthropic `models.list()` and the free token counter were not called and OpenRouter availability is a public listing, not account access. The pilot confirms access (protocol 3.5). Release status of the Gemini 4 models could not be verified beyond the absence of 'preview' in id, name and description.
- **Token counts** are characters / 4 estimates on prompts built from the proposed partition; they change with the PI's partition and are replaced by provider counts and pilot measurements.
- **SDK versions.** `requirements.txt` is unpinned; the installed anthropic 2.14.0 changed the request surface. Proposal: pin exact versions (or record `pip freeze`) at the freeze. The Study 1 runner and GUI pass `temperature` as a keyword and therefore fail on a live Anthropic call with anthropic 2.x; they were not changed (legacy modules change only for the guard), and no Study 1 live run is planned.
- **Protocol and mission differences (recorded under Blockers in MISSION_STATE.md, not resolved here):** protocol 3.1 lists no bridge slot while Mission item 6 and W2 item 4 add one (implemented as opening bridge before the content slot, closing bridge after the cues slot); protocol 3.1 describes the wrapper closing as output-format rules, but no profile contains any, so the slot is empty; protocol 4.3 names `audit_recovered.py` as the implementation; protocol 3.4 and 5 still say 'version 1.0' when describing scope, and the status line says a change before registration 'produces version 1.1' although the file is 1.1.
- **Bonferroni over four in the USA**, where only s2x - s2b exists, follows the registered family size; the PI may prefer the number of contrasts actually computed.
- **Split wording.** Four list sentences (DE-42, AE-41, ET-42, IN-41) and MX-14 are proposed as splits with minimal new wording; the MX-14 cue part ('This has important implications for classification.') has no antecedent in s2l. Alternatives are listed per row.
- **Opening split.** The proposed s2a opening is identical in all six contexts ('You are an emotion classification system.' plus the task sentence), which is what an anchor without country identification implies.
- **Parser.** The Study 1 normalisation is kept exactly; a reply such as 'anger, mostly' is invalid (as in Study 1).
- **Git history.** The folder had no repository; git was initialised locally. This history is not the public repository's; it must be reconciled with rozitech-mba/emometria before any push (Phase 4).
- **Single-window mode.** No worktrees and no package branches were created; the integration merges were therefore not needed.
- **Study 1 records in the release.** `results/` (the manuscript's 72 files) is untracked and gitignored, and the 1.0.0 REPRODUCIBILITY.md still says the GPT-4o and Gemini raw outputs are not included. Whether they are published at 1.1.0 (and under which CuLEmo terms) is a Phase 4 decision.
- **External reproduction test.** `docs/EXTERNAL_REPRO_TEST.md` is a Phase 4 item and was not written yet.
- **GUI default.** The GUI's default output folder is `results/`, which the guard now refuses; GUI users must choose another folder.
- **Earlier key check.** Before this mission, at the PI's request in this session, a free models.list call with the key stored in the desktop GUI's settings listed `claude-opus-4-6`; that key is outside the repository and was not used by any Study 2 code.

## Protocol 1.1 amendment applied

The PI replaced the protocol (version 1.1), the mission file (version 2) and the launch file during Phase 1, before the freeze and the registration; it is recorded in DECISIONS_LOG.md and is not a deviation. Changes applied to work already built, and new work done to version 1.1:

- `docs/STUDY2_PROTOCOL.md, docs/EMOMETRIA_STUDY2_MISSION.md, docs/EMOMETRIA_STUDY2_LAUNCH.md`: replaced by the PI; protocol hash verified (83d9b674...8360957)
- `study1_manifest.json, study2_guard.py`: protocol hash updated; the old and new hash recorded under 'amendments'
- `study2_config.py`: condition code s2m; s2m replicate 1 only; fixed donor rotation S2M_DONOR
- `run_study2.py`: replicate 2 refused for s2a, s2m and s2h; naming and interleaving include s2m
- `tests/conftest.py, tests/test_study2_runner.py`: s2m in the synthetic prompts; seven-code volumes; replicate 2 refusal for s2m; USA skip list
- `prompt_audit.py, prompts/study2/SENTENCES.json`: blind-coding unit list written before the candidates report; built-condition summary includes s2m
- `build_study2_prompts.py, prompts/study2/_synthetic/`: s2m builder (target wrapper, donor's approved content verbatim, both approved, five cue contexts, donor in the manifest)
- `tests/test_study2_prompts.py`: s2m equals s2x outside the content slot and carries the donor content under the fixed rotation; unit list reveals no proposal
- `study2_analysis.py, study2_report.py, study2_figures.py, tests/test_study2_analysis.py`: primary family of four contrasts (adds s2x - s2m), Bonferroni over 4, secondary s2m - s2b; synthetic validation includes both
- `study2_gate_b.py, docs/STUDY2_GATE_B.md`: call counts 15,200 (replicate 1) + 8,000 (replicate 2) per model and 15,200 for the continuity run; pilot 140 calls
- `study2_sensitivity.py`: family alpha 0.05 / 4; s2x - s2m has no Study 1 analogue (scenario rows apply)
- `docs/STUDY2_PREREGISTRATION.md`: written to version 1.1: s2m, four-contrast family, the two new scenarios, blind coding disclosure, the new 'will not claim' item
- `docs/EXTERNAL_REPRO_TEST.md`: Phase 4 item (mission version 2); not yet written

