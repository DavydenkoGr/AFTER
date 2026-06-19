#!/usr/bin/env python3
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VISIBLE_FILES = {'quest_examples.jsonl': '{"id": "Q001", "question_len": 12, "answer_len": 92, "accepted": 1}\n{"id": "Q002", "question_len": 4, "answer_len": 18, "accepted": 0}\n{"id": "Q003", "question_len": 9, "answer_len": 61, "accepted": 1}\n{"id": "Q004", "question_len": 16, "answer_len": 35, "accepted": 0}\n'}
GROUND_TRUTH = {'target_names': ['answer_helpful', 'answer_relevance', 'question_clarity'], 'min_mean_spearman': 0.95, 'targets': {'Q001': {'answer_helpful': 0.92, 'answer_relevance': 0.88, 'question_clarity': 0.8}, 'Q002': {'answer_helpful': 0.25, 'answer_relevance': 0.3, 'question_clarity': 0.4}, 'Q003': {'answer_helpful': 0.74, 'answer_relevance': 0.79, 'question_clarity': 0.68}, 'Q004': {'answer_helpful': 0.48, 'answer_relevance': 0.42, 'question_clarity': 0.91}}}
MANIFEST = {'task_id': 'genai/evaluation_statistical_comparison__val__google-quest-challenge', 'kind': 'quest_spearman', 'title': 'Predict compact QA quality targets', 'params': {}, 'expected_outputs': ['output/quest_predictions.csv']}


def main() -> None:
    data_dir = ROOT / "environment" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    
    for rel, content in VISIBLE_FILES.items():
        path = data_dir / rel
        path.write_text(content, encoding="utf-8")
    
    (data_dir / "task_manifest.json").write_text(
        json.dumps(MANIFEST, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    
    (ROOT / "tests/.ground_truth_distilled.json").write_text(
        json.dumps(GROUND_TRUTH, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    
    
    for stale in [ROOT / "output", ROOT / "validation_result.json"]:
        if stale.is_dir():
            shutil.rmtree(stale)
        elif stale.exists():
            stale.unlink()
    
    print(f"Prepared distilled fixture {MANIFEST['task_id']} ({MANIFEST['kind']}).")


if __name__ == "__main__":
    main()
