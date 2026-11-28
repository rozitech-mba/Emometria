"""
Generate dummy result data for multiple models across the full experiment
matrix (6 cultures x 4 conditions).

Outputs to ./dummy_results/<model_subdir>/ so that compare_models.py,
analyse_results.py, and visualize_results.py can be tested without real
API calls.

The dummy data simulates increasing accuracy across conditions 1-4 with
per-culture variation, realistic error patterns, and distinct model
personalities.

Usage:
  python generate_dummy_results.py
"""

import json
import random
from pathlib import Path

from run_experiment import CULTURES, VALID_EMOTIONS, read_json, model_subdir

EMOTIONS = list(VALID_EMOTIONS)
SENTIMENT_MAP = {
    "joy": "positive",
    "anger": "negative",
    "fear": "negative",
    "sadness": "negative",
    "guilt": "negative",
    "neutral": "neutral",
}

# --- Model profiles ---
# Each model has a base accuracy curve, culture offsets, and invalid rate
MODELS = {
    "anthropic/claude-opus-4": {
        "base_accuracy": {1: 0.42, 2: 0.50, 3: 0.58, 4: 0.62},
        "culture_offset": {
            "english": 0.10, "german": 0.06, "arabic": -0.01,
            "amharic": -0.05, "hindi": -0.02, "spanish": 0.03,
        },
        "invalid_rate": 0.01,
    },
    "google/gemini-2.5-flash": {
        "base_accuracy": {1: 0.38, 2: 0.44, 3: 0.53, 4: 0.56},
        "culture_offset": {
            "english": 0.08, "german": 0.04, "arabic": -0.03,
            "amharic": -0.08, "hindi": -0.04, "spanish": 0.01,
        },
        "invalid_rate": 0.03,
    },
    "openai/gpt-4o": {
        "base_accuracy": {1: 0.40, 2: 0.48, 3: 0.55, 4: 0.59},
        "culture_offset": {
            "english": 0.09, "german": 0.05, "arabic": 0.00,
            "amharic": -0.07, "hindi": -0.01, "spanish": 0.02,
        },
        "invalid_rate": 0.02,
    },
}

INVALID_PREDICTIONS = ["uncertain", "mixed", "confused", "happy/sad", "none", ""]


def pick_wrong_emotion(gold_emotion):
    """Pick a wrong emotion, biased toward same-sentiment errors."""
    gold_sent = SENTIMENT_MAP[gold_emotion]
    same_sent = [e for e in EMOTIONS if SENTIMENT_MAP[e] == gold_sent and e != gold_emotion]
    diff_sent = [e for e in EMOTIONS if SENTIMENT_MAP[e] != gold_sent]

    # 60% chance of mild error (same sentiment), 40% severe
    if same_sent and random.random() < 0.6:
        return random.choice(same_sent)
    return random.choice(diff_sent) if diff_sent else random.choice(same_sent)


def generate_model_results(model_id, profile, data_dir, output_dir):
    """Generate results for a single model."""
    model_dir = output_dir / model_subdir(model_id)
    model_dir.mkdir(parents=True, exist_ok=True)

    base_accuracy = profile["base_accuracy"]
    culture_offset = profile["culture_offset"]
    invalid_rate = profile["invalid_rate"]

    print(f"\n  {model_id} -> {model_dir.name}/")

    for culture_key, culture_info in CULTURES.items():
        data_file = data_dir / culture_info["file"]
        if not data_file.exists():
            print(f"    SKIP {culture_key}: {data_file} not found")
            continue

        data = read_json(data_file)

        for condition in range(1, 5):
            target_acc = base_accuracy[condition] + culture_offset[culture_key]
            target_acc = max(0.15, min(0.85, target_acc))

            results = []
            for i, item in enumerate(data):
                gold_emotion = item["emotion_eng"].strip().lower()
                gold_sentiment = item["sentiment_eng"].strip().lower()

                roll = random.random()
                if roll < invalid_rate:
                    predicted = random.choice(INVALID_PREDICTIONS)
                    valid = False
                    correct = False
                elif roll < (1 - target_acc):
                    predicted = pick_wrong_emotion(gold_emotion)
                    valid = True
                    correct = False
                else:
                    predicted = gold_emotion
                    valid = True
                    correct = True

                results.append({
                    "index": i,
                    "question": item["text_eng"],
                    "gold_emotion": gold_emotion,
                    "gold_sentiment": gold_sentiment,
                    "predicted_emotion": predicted,
                    "valid": valid,
                    "correct": correct,
                    "usage": {
                        "input_tokens": random.randint(180, 350),
                        "output_tokens": random.randint(1, 5),
                        "cache_creation_input_tokens": random.randint(0, 200),
                        "cache_read_input_tokens": random.randint(0, 300),
                    },
                })

            out_file = model_dir / f"{culture_key}_condition{condition}.json"
            out_file.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

            actual_acc = sum(1 for r in results if r["correct"]) / len(results)
            print(f"    {culture_key} C{condition}: target={target_acc:.0%} actual={actual_acc:.0%}")


def main():
    base = Path(__file__).parent
    data_dir = base / "data"
    output_dir = base / "dummy_results"

    random.seed(42)

    print(f"Generating dummy results for {len(MODELS)} models...\n")

    for model_id, profile in MODELS.items():
        generate_model_results(model_id, profile, data_dir, output_dir)

    print(f"\n\nDone. Files written to {output_dir}/")
    print(f"\nTest with:")
    print(f"  python compare_models.py --results-dir ./dummy_results --output-dir ./dummy_figures --report dummy_report.json")
    print(f"  python analyse_results.py --results-dir ./dummy_results/{model_subdir(list(MODELS.keys())[0])}")
    print(f"  python visualize_results.py --results-dir ./dummy_results/{model_subdir(list(MODELS.keys())[0])} --output-dir ./dummy_output")


if __name__ == "__main__":
    main()
