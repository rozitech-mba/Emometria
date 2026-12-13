# Experimental design

This document describes the design of Study 1 (Emometria 1.0.0, the MBA dissertation) as it was run, and that is its purpose; Study 2 and Study 2b have their own protocols (`docs/STUDY2_PROTOCOL.md`, `docs/STUDY2B_PROTOCOL.md`).

This document describes the design of the experiment that Emometria was built to run. It records the structure (the cultures, conditions, models, and counts) and points to the dissertation for the underlying theory and the interpretation of results. It does not duplicate the dissertation's argument.

## Overview

The experiment isolates a single manipulation (the **depth of cultural context** supplied to a model) and measures its effect on emotion-classification accuracy. Everything else is held fixed: the benchmark items, the six-class label vocabulary, and the decoding parameters (`temperature = 0`, `max_tokens = 16`).

```
4 conditions × 6 cultures × 3 models × 400 items = 28,800 classifications
```

## The six cultures

Each culture is represented by 400 items drawn from the CuLEmo benchmark (Belay et al., 2025). The source-language data file maps to a culture and country as follows:

| Culture (country) | Source data file |
| --- | --- |
| USA (United States of America) | `data/english_eng.json` |
| Germany | `data/german_eng.json` |
| UAE (United Arab Emirates) | `data/arabic_eng.json` |
| Ethiopia | `data/amharic_eng.json` |
| India | `data/hindi_eng.json` |
| Mexico | `data/spanish_eng.json` |

The mapping is defined in [run_experiment.py](../run_experiment.py).

## The four context conditions

The four conditions form an ordered ladder of increasing cultural richness. They are applied to the same items, paired by index, so that any difference in accuracy is attributable to the change in context rather than to a change in the items.

- **C1: No Context.** Bare classification with no cultural information. The model is asked only to pick the single most likely emotion from the fixed six-class set. This is the baseline.

- **C2: Country Label.** The CuLEmo-style framing, prepending "You live in {country}" to the task. This is the lightest possible cultural cue: a label, with no explanatory content.

- **C3: Cultural Prompt.** A culturally enriched system prompt that describes the culture's emotional display rules, expression norms, communication style, self-construal, and appraisal patterns. No academic citations are included.

- **C4: Cited Cultural Prompt.** The same enriched prompt as C3, with inline academic citations added. This condition tests whether explicit epistemic anchoring (citing sources for the cultural claims) changes the model's behaviour beyond the content of the claims themselves.

## The cultural prompt construction

The cultural system prompts live in [prompts/](../prompts/), as two variants per culture:

```
prompts/<country>_uncited.txt    # used for C3
prompts/<country>_cited.txt      # used for C4
```

Each prompt encodes documented **cultural dimensions** for the experimental manipulation: display rules, expression norms, communication style (high- vs low-context), self-construal (independent vs interdependent), and appraisal patterns. The cited variant adds inline references to the literature behind each claim; the uncited variant contains the same substantive content without the references. The C3/C4 pair therefore differs only in the presence of citations, isolating the epistemic-anchoring question.

These prompts are an experimental instrument. They encode cultural dimensions for the purpose of the manipulation and should not be read as definitive or exhaustive descriptions of any culture.

## The three models

| Model | Provider routing |
| --- | --- |
| Claude Opus 4.6 | Native Anthropic SDK |
| GPT-4o | OpenRouter |
| Gemini 3 Flash Preview | OpenRouter |

All three are driven through one provider-agnostic classification path with identical prompts and decoding parameters, so the models remain comparable under the manipulation.

## Why context richness matters

The design asks whether telling a model *more* about a culture (moving from no cue, to a label, to a rich description, to a cited rich description) makes it better at predicting how someone from that culture would feel. The four-level ladder is what allows the question to be answered with an ordered-trend test rather than a single before/after comparison: it can distinguish a steady monotonic improvement from a one-step jump or a non-monotonic pattern. The theoretical motivation for expecting (or not expecting) such an effect is developed in the dissertation.

## Why uneven results across cultures matter

The effect of added context is not uniform across the six cultures. Some cultures show a large gain as context deepens; others show little change or a decline. This unevenness is itself a finding: it indicates that "more cultural context" is not a generically beneficial intervention, and that the value of context depends on the culture (and on the model). The per-culture and per-model breakdowns in `dissertation_ch4_export/` are where this is quantified; the dissertation interprets why the pattern looks as it does. See [RESULTS_OVERVIEW.md](RESULTS_OVERVIEW.md) for a careful factual summary.

## Statistical framework

The collected predictions are analysed with:

- **Cochran's Q**: omnibus test across the four conditions.
- **McNemar with Bonferroni correction**: pairwise adjacent-condition contrasts.
- **Page's L**: ordered-trend test across C1→C4.
- **Cohen's h**: effect size for accuracy differences.
- **Paired-bootstrap confidence intervals**: 10,000 resamples, random seed 42.

The justification for these choices, and the interpretation of what they show, belongs to the dissertation. This repository reports the numbers; for the theory and the discussion, see:

> Qzamil, R. (2026) 'Does Richer Cultural Context Improve AI Emotion Inference? A Multi-Model, Four-Level Comparison of Cultural Contextualisation Depth', MBA dissertation, University of Cumbria / Robert Kennedy College.
