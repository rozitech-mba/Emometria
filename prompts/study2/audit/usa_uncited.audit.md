# Prompt audit: prompts/usa_uncited.txt

Automatic candidates from prompt-audit-1 (sha256 of the file a6937c0cbbf835184f7bc5f6f0879f2a40c8ca24b0671fd7e058518300e86fde). A candidate finder for human review; it does not decide what a clean prompt is and does not prove the absence of leakage. Decisions live in prompts/study2/decisions.yaml.

Reconstructs the file exactly from its units: True.

| id | text | auto tag | confidence | reason | notes |
|---|---|---|---|---|---|
| US-01 | You are an emotion classification system with expertise in the emotional expression patterns of mainstream United States culture. | wrapper/role | 0.80 | role framing that also names the culture; split candidate (role part kept in s2a, country part omitted) | split_candidate:role+country_identification |
| US-02 | You are being asked to predict how a person living in the United States would feel in a given situation. | wrapper/country_identification | 0.90 | names the country the person lives in |  |
| US-03 | Your task is to select the single most likely emotion from a fixed set: joy, fear, sadness, anger, guilt, or neutral. | wrapper/task_instruction | 0.95 | task instruction with the fixed label set |  |
| US-04 | When making your prediction, apply the following cultural knowledge: | wrapper/bridge | 0.95 | introduces or refers back to the cultural knowledge |  |
| US-05 | **Display rules.** | content | 1.00 | section heading of the cultural exposition |  |
| US-06 | American culture generally permits and encourages open emotional expression, particularly of positive emotions. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-07 | Positive affect is not merely tolerated but actively valued as a social signal of well-being, competence, and likability. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-08 | Americans tend to endorse the expression of contempt and disgust more readily than many other Western cultures, while being comparatively less comfortable with open displays of anger and sadness in professional or public contexts. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-09 | There is a cultural expectation to display positive emotions even toward relative strangers and out-group members — smiling at service workers, expressing enthusiasm in casual interactions, and maintaining an upbeat tone in professional settings are all normative. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-10 | Failure to display expected positive affect can itself be read as a negative social signal. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-11 | This positivity norm is pervasive: customer service interactions, workplace greetings, and casual encounters all carry an implicit expectation of friendliness, and deviation from that baseline is noticed and interpreted as meaningful. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-12 | **Expression norms.** | content | 1.00 | section heading of the cultural exposition |  |
| US-13 | The cultural ideal favours high-arousal positive states — excitement, enthusiasm, and overt happiness are valued over calm contentment or quiet satisfaction. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-14 | This means that subdued positive expressions may be under-read as neutral, while high-arousal positive displays are the culturally expected register for situations that warrant positive emotion. | content | 0.50 | no cue pattern; boundary note for review | soft_directive: reading or attention instruction without a label; label_tendency: names a label or its absence without a number |
| US-15 | Negative emotions, when expressed, tend toward explicit and direct articulation rather than implication. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-16 | Americans are more likely to name their emotional state verbally ("I'm frustrated," "That makes me angry") than to communicate it solely through behavioural shifts or contextual signals. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-17 | Emotional authenticity is prized — the cultural expectation is that expressed emotions should correspond to genuinely felt states, and performative emotional display without genuine feeling can be viewed as manipulative or inauthentic. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-18 | There is also a strong cultural norm around emotional resilience and recovery — while expressing negative emotion is acceptable, prolonged dwelling on negative states without movement toward resolution can be perceived as a failure to cope. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-19 | **Communication style.** | content | 1.00 | section heading of the cultural exposition |  |
| US-20 | The United States is a low-context communication culture. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-21 | Emotional meaning is typically carried by the explicit content of what is said rather than by what is left unsaid, implied through situational context, or communicated through silence and omission. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-22 | When Americans express emotion indirectly, it is more often a deliberate rhetorical choice (sarcasm, understatement for effect, humour as deflection) than a default mode of communication. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-23 | Directness is valued in emotional communication — saying what you mean and meaning what you say is a cultural norm. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-24 | Ambiguity in emotional expression is more likely to be read as confusion or mixed feelings than as a culturally appropriate form of indirection. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-25 | **Self-construal.** | content | 1.00 | section heading of the cultural exposition |  |
| US-26 | American culture is strongly individualist, with an independent self-construal orientation. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-27 | Emotions are understood primarily as internal states belonging to the individual, arising from personal goals, preferences, and experiences. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-28 | Emotional expression is seen as authentic self-disclosure, and suppression of genuine emotion can be viewed negatively as inauthenticity or emotional repression. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-29 | The individual's right to feel and express their emotions is culturally protected. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-30 | This means emotional responses tend to reflect the speaker's personal felt experience rather than relational obligations, social role expectations, or anticipated group consequences. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-31 | "How do I feel about this?" is the natural frame, not "How should I feel about this given my role?" | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-32 | **Appraisal patterns.** | content | 1.00 | section heading of the cultural exposition |  |
| US-33 | In American culture, personal autonomy, individual achievement, and fairness are core values that shape emotional appraisal. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-34 | Situations that threaten personal freedom or choice tend to elicit anger rather than acceptance — being told what to do, having decisions made on one's behalf, or being denied agency are reliably anger-provoking. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-35 | Violations of perceived fairness — being treated unequally, being cheated, having rules applied inconsistently — are strong anger triggers. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-36 | Achievement and recognition elicit joy, while personal failure elicits guilt or sadness depending on whether the failure is framed as a moral lapse (guilt) or a loss (sadness). | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-37 | Social norm violations in public spaces are less likely to provoke strong emotion than in more collectivist cultures — Americans tend toward neutral responses to behaviours that do not directly affect them personally, reflecting a live-and-let-live orientation rooted in individualism. | content | 0.50 | no cue pattern; boundary note for review | label_tendency: names a label or its absence without a number |
| US-38 | Privacy is highly valued, and intrusions into personal life or decision-making are appraised as violations deserving of anger. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-39 | Tipping, queuing, and other transactional social norms carry moral weight, and failing to honour them can trigger guilt in the person who violates them. | content | 0.70 | no wrapper, bridge or cue pattern matched |  |
| US-40 | Use this cultural knowledge to inform your emotion prediction. | wrapper/bridge | 0.95 | introduces or refers back to the cultural knowledge |  |
| US-41 | Pay attention to the high value placed on positive affect, the directness of expression, the individual-centred framing of emotional experience, and the appraisal of autonomy and fairness as key triggers. | content | 0.50 | no cue pattern; boundary note for review | soft_directive: reading or attention instruction without a label |
