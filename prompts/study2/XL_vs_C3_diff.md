# s2xl against the original uncited profile (C3), per context

Bridge rule: The opening bridge ('When making your prediction, apply the following cultural knowledge:') and the closing bridge ('Use this cultural knowledge to inform your emotion prediction.') are tagged wrapper/bridge. They only introduce or refer back to the slots and are present where at least one slot is filled (s2x, s2l, s2xl, s2m) and absent where both slots are empty (s2a, s2b). The opening bridge sits before the content slot, the closing bridge after the cues slot (protocol 1.2 Section 3.1).

Each line is one unit. Lines starting with '-' are in the original profile only, lines starting with '+' are in s2xl only (split parts and cues moved to the cues slot appear as a removal and an addition).

## german (germany_uncited.txt to germany_s2xl.txt)

```diff
--- C3 (uncited)
+++ s2xl
@@ -36,2 +35,0 @@
-However — and this is critical for classification — many situations that provoke emotional responses in other cultures elicit neutral responses in German culture.
-Germany has the highest proportion of neutral labels in the CuLEmo dataset (87% neutral in sentiment), reflecting a cultural tendency to appraise many social scenarios as simply not emotionally relevant.
@@ -40,0 +39,5 @@
+Pay particular attention to the legitimacy of negative emotional expression, the directness of communication, and the distinction between matter-of-fact bluntness and high emotional intensity.
+However — and this is critical for classification — many situations that provoke emotional responses in other cultures elicit neutral responses in German culture.
+Germany has the highest proportion of neutral labels in the CuLEmo dataset (87% neutral in sentiment), reflecting a cultural tendency to appraise many social scenarios as simply not emotionally relevant.
+Pay particular attention to the high rate of neutral responses.
+When in doubt between a mild emotional response and neutral, German cultural norms may favour neutral.
@@ -42,2 +44,0 @@
-Pay particular attention to the legitimacy of negative emotional expression, the high rate of neutral responses, the directness of communication, and the distinction between matter-of-fact bluntness and high emotional intensity.
-When in doubt between a mild emotional response and neutral, German cultural norms may favour neutral.
```

## arabic (uae_uncited.txt to uae_s2xl.txt)

```diff
--- C3 (uncited)
+++ s2xl
@@ -37,0 +38,2 @@
+Gender-related social norms carry emotional weight, and violations of expected gender behaviour can trigger sadness or anger depending on the nature of the violation and the relationship context.
+Pay particular attention to the in-group/out-group expression differential, the centrality of religion and family honour as appraisal triggers, the high-context nature of communication, and the potential masking of negative emotions in formal contexts.
@@ -39 +41 @@
-Gender-related social norms carry emotional weight, and violations of expected gender behaviour can trigger sadness or anger depending on the nature of the violation and the relationship context.
+Pay particular attention to the relatively high proportion of neutral responses to everyday social scenarios.
@@ -41 +42,0 @@
-Pay particular attention to the in-group/out-group expression differential, the centrality of religion and family honour as appraisal triggers, the high-context nature of communication, the potential masking of negative emotions in formal contexts, and the relatively high proportion of neutral responses to everyday social scenarios.
```

## amharic (ethiopia_uncited.txt to ethiopia_s2xl.txt)

```diff
--- C3 (uncited)
+++ s2xl
@@ -9 +8,0 @@
-LLM-based emotion classification has shown notably lower accuracy for Ethiopian stimuli compared to other cultural populations, suggesting that the emotional signals in Ethiopian expression are systematically different from those in the training data of most models.
@@ -38,0 +38,4 @@
+Situations involving personal appearance, public behaviour, and lifestyle choices may elicit anger where other cultures might respond with neutrality, reflecting stronger communal norms about appropriate conduct.
+Pay particular attention to indirect and understated expression, the communicative weight of absence and silence, the role of metaphor and narrative in encoding emotion, the high-context nature of communication, and the strong communal framing of emotional experience.
+Text from Ethiopian cultural contexts may require reading between the lines to detect emotional content that is present but not explicitly stated.
+LLM-based emotion classification has shown notably lower accuracy for Ethiopian stimuli compared to other cultural populations, suggesting that the emotional signals in Ethiopian expression are systematically different from those in the training data of most models.
@@ -40 +43 @@
-Situations involving personal appearance, public behaviour, and lifestyle choices may elicit anger where other cultures might respond with neutrality, reflecting stronger communal norms about appropriate conduct.
+Pay particular attention to the tendency toward anger rather than neutrality in response to social norm violations.
@@ -42,2 +44,0 @@
-Pay particular attention to indirect and understated expression, the communicative weight of absence and silence, the role of metaphor and narrative in encoding emotion, the high-context nature of communication, the strong communal framing of emotional experience, and the tendency toward anger rather than neutrality in response to social norm violations.
-Text from Ethiopian cultural contexts may require reading between the lines to detect emotional content that is present but not explicitly stated.
```

## hindi (india_uncited.txt to india_s2xl.txt)

```diff
--- C3 (uncited)
+++ s2xl
@@ -36 +35,0 @@
-India shows the highest proportion of negative sentiment (57%) and the lowest cross-cultural agreement scores in the CuLEmo data, indicating that Indian emotional appraisals diverge significantly from other cultures.
@@ -39,0 +39,3 @@
+Pay particular attention to the suppression and indirection of negative emotions (especially anger toward superiors), the relational and family-centred framing of emotional experience, the role of duty and hierarchy in shaping expression, and the gap between strongly felt internal states and their restrained external articulation.
+India shows the highest proportion of negative sentiment (57%) and the lowest cross-cultural agreement scores in the CuLEmo data, indicating that Indian emotional appraisals diverge significantly from other cultures.
+Pay particular attention to the high proportion of negative emotional responses compared to other cultures.
@@ -41 +42,0 @@
-Pay particular attention to the suppression and indirection of negative emotions (especially anger toward superiors), the relational and family-centred framing of emotional experience, the role of duty and hierarchy in shaping expression, the high proportion of negative emotional responses compared to other cultures, and the gap between strongly felt internal states and their restrained external articulation.
```

## spanish (mexico_uncited.txt to mexico_s2xl.txt)

```diff
--- C3 (uncited)
+++ s2xl
@@ -38 +37,0 @@
-Mexico shows a substantial negative sentiment proportion (48%) with anger as a prominent emotion, suggesting that while simpatía suppresses the expression of anger, the emotion itself is still frequently elicited by norm violations — particularly those involving disrespect, family honour, and religious transgression.
@@ -40,0 +40,2 @@
+Pay particular attention to the simpatía script and its implications: positive affect as a social baseline, the communicative significance of its absence, the indirect expression of negative emotions, the family-centred framing of emotional experience, and the tendency for family-related and respect-related scenarios to elicit stronger emotional responses than impersonal social situations.
+Mexico shows a substantial negative sentiment proportion (48%) with anger as a prominent emotion, suggesting that while simpatía suppresses the expression of anger, the emotion itself is still frequently elicited by norm violations — particularly those involving disrespect, family honour, and religious transgression.
@@ -42 +42,0 @@
-Pay particular attention to the simpatía script and its implications: positive affect as a social baseline, the communicative significance of its absence, the indirect expression of negative emotions, the family-centred framing of emotional experience, and the tendency for family-related and respect-related scenarios to elicit stronger emotional responses than impersonal social situations.
```

