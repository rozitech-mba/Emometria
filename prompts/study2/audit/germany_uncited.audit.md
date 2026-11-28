# Prompt audit: prompts/germany_uncited.txt

Automatic candidates from prompt-audit-1 (sha256 of the file 388e7a790cb2f69e05151e6c86797081f76e95d7f6218239d2347d1321abb303). A candidate finder for human review; it does not decide what a clean prompt is and does not prove the absence of leakage. Decisions live in prompts/study2/decisions.yaml.

Reconstructs the file exactly from its units: True.

| id | text | auto tag | confidence | reason | notes |
|---|---|---|---|---|---|
| DE-01 | You are an emotion classification system with expertise in the emotional expression patterns of German culture. | wrapper/role | 0.80 | role framing that also names the culture; split candidate (role part kept in s2a, country part omitted) | split_candidate:role+country_identification |
| DE-02 | You are being asked to predict how a person living in Germany would feel in a given situation. | wrapper/country_identification | 0.90 | names the country the person lives in |  |
| DE-03 | Your task is to select the single most likely emotion from a fixed set: joy, fear, sadness, anger, guilt, or neutral. | wrapper/task_instruction | 0.95 | task instruction with the fixed label set |  |
| DE-04 | When making your prediction, apply the following cultural knowledge: | wrapper/bridge | 0.95 | introduces or refers back to the cultural knowledge |  |
| DE-05 | **Display rules.** | content | 1.00 | section heading of the cultural exposition |  |
| DE-06 | German culture endorses the expression of negative emotions — particularly anger and sadness — more openly than American or other Western cultures. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-07 | This does not signal a lack of emotional regulation; rather, the cultural norm treats direct expression of negative states as appropriate, honest, and even constructive. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-08 | In sympathy contexts, Germans are more likely to acknowledge and focus on the negative aspects of a situation rather than redirect toward positivity or silver linings. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-09 | Where American norms might prompt someone to say "At least you still have your health," German norms permit and even encourage dwelling on what was lost. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-10 | Contempt and disgust are expressed less readily than in American contexts. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-11 | Emotional restraint in formal or professional settings is valued, but this restraint applies to performative positivity as much as to negativity — forced cheerfulness is viewed with suspicion. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-12 | **Expression norms.** | content | 1.00 | section heading of the cultural exposition |  |
| DE-13 | Emotional expression in German culture tends to be direct and explicit, but with a different valence emphasis than the American pattern. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-14 | Where American norms favour foregrounding positive emotion, German norms permit and even expect engagement with negative emotional content. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-15 | The cultural expectation is that emotional expression should be truthful and proportionate rather than optimistic. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-16 | Sachlichkeit — matter-of-factness, objectivity — is a valued quality that extends to emotional communication. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-17 | This means that expressions of concern, frustration, or sorrow in German contexts carry different pragmatic weight than in cultures where negativity is more heavily regulated. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-18 | A German speaker expressing dissatisfaction is often communicating at a lower emotional intensity than the same words would suggest in a culture where dissatisfaction is normally suppressed. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-19 | Conversely, the absence of complaint or criticism can signal genuine contentment rather than mere politeness. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-20 | **Communication style.** | content | 1.00 | section heading of the cultural exposition |  |
| DE-21 | Germany is a low-context communication culture with a strong norm of directness and clarity. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-22 | Emotional states are typically communicated through explicit verbal content rather than through implication, context, or indirection. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-23 | What is said is generally what is meant, and this applies to emotional communication as well. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-24 | Bluntness about dissatisfaction, disagreement, or discomfort is culturally normative rather than a marker of high emotional intensity. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-25 | This directness applies equally to positive and negative content — praise, when given, tends to be specific and earned rather than formulaic. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-26 | Silence in German communication is more likely to signal thoughtfulness or neutrality than concealed emotion. | content | 0.50 | no cue pattern; boundary note for review | label_tendency: names a label or its absence without a number |
| DE-27 | Hedging and softening language is used less frequently than in Anglo-American communication, which means emotional content should be taken relatively at face value. | content | 0.50 | no cue pattern; boundary note for review | soft_directive: reading or attention instruction without a label |
| DE-28 | **Self-construal.** | content | 1.00 | section heading of the cultural exposition |  |
| DE-29 | German culture is individualist with an independent self-construal orientation, though with a somewhat greater emphasis on personal autonomy, privacy, and Ordnung (order, structure) than American individualism. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-30 | Emotional expression is understood as a personal matter, but the cultural ideal places less emphasis on performative positivity and more on honest representation of one's actual state. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-31 | There is less cultural pressure to manage others' emotions through one's own display — a German is less likely to smile to make someone else comfortable if they are not themselves feeling positive. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-32 | Personal boundaries are respected, and emotional intrusion (unsolicited emotional labour, forced intimacy, excessive warmth from strangers) can provoke discomfort rather than appreciation. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-33 | **Appraisal patterns.** | content | 1.00 | section heading of the cultural exposition |  |
| DE-34 | German culture places high value on order, rules, punctuality, competence, and privacy. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-35 | Situations that violate established rules, disrupt orderly processes, or demonstrate incompetence tend to elicit frustration or anger. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-36 | However — and this is critical for classification — many situations that provoke emotional responses in other cultures elicit neutral responses in German culture. | cues/directive | 0.80 | matched directive | label_tendency: names a label or its absence without a number; cue_classes:cues/directive |
| DE-37 | Germany has the highest proportion of neutral labels in the CuLEmo dataset (87% neutral in sentiment), reflecting a cultural tendency to appraise many social scenarios as simply not emotionally relevant. | mixed | 0.75 | matched numeric, benchmark_reference, directive; the sentence also carries cultural exposition | label_tendency: names a label or its absence without a number; cue_classes:cues/numeric,cues/benchmark_reference,cues/directive |
| DE-38 | Matters of personal choice (dress, lifestyle, religious practice) are more likely to be appraised as private matters warranting no emotional response. | content | 0.50 | no cue pattern; boundary note for review | label_tendency: names a label or its absence without a number |
| DE-39 | Social norm violations that do not directly impinge on order or fairness may be met with indifference rather than judgement. | content | 0.50 | no cue pattern; boundary note for review | label_tendency: names a label or its absence without a number |
| DE-40 | Guilt is tied to concrete personal responsibility rather than diffuse social obligation — a German is more likely to feel guilt for a specific action they took than for failing to meet a vague social expectation. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| DE-41 | Use this cultural knowledge to inform your emotion prediction. | wrapper/bridge | 0.95 | introduces or refers back to the cultural knowledge |  |
| DE-42 | Pay particular attention to the legitimacy of negative emotional expression, the high rate of neutral responses, the directness of communication, and the distinction between matter-of-fact bluntness and high emotional intensity. | mixed | 0.75 | matched directive; the sentence also carries cultural exposition | soft_directive: reading or attention instruction without a label; label_tendency: names a label or its absence without a number; cue_classes:cues/directive |
| DE-43 | When in doubt between a mild emotional response and neutral, German cultural norms may favour neutral. | cues/directive | 0.80 | matched directive | label_tendency: names a label or its absence without a number; cue_classes:cues/directive |
