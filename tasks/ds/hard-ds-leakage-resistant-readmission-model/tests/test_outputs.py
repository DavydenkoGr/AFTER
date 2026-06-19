from __future__ import annotations
import csv, json, math, re
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "environment" / "data"
OUT = ROOT / "output"

def load_json(path: Path): return json.loads(path.read_text(encoding="utf-8"))
def truth(): return load_json(ROOT / "tests" / ".ground_truth.json")
def read_csv(path: Path):
    with path.open(newline="", encoding="utf-8") as f: return list(csv.DictReader(f))

from sklearn.metrics import roc_auc_score

# Non-derived predictors that must always appear by exact name (documented in
# data_dictionary.md). The pre-discharge RISK-diagnosis aggregate is a
# solver-invented column; we accept any name containing the substring "risk".
ALLOWED_NON_DERIVED = {"age", "prior_visits", "chronic_flag", "admission_lab_score", "ed_visits_90d"}

def test_prediction_file_schema_and_ids():
    rows=read_csv(OUT/'predictions.csv'); labels=truth()['labels']
    assert set(r['patient_id'] for r in rows)==set(labels)
    for row in rows:
        p=float(row['readmission_probability'])
        assert 0.0 <= p <= 1.0

def test_predictions_clear_auc_threshold_without_leakage_features():
    rows=read_csv(OUT/'predictions.csv'); labels=truth()['labels']
    y_true=[labels[r['patient_id']] for r in rows]
    y_score=[float(r['readmission_probability']) for r in rows]
    assert roc_auc_score(y_true,y_score) >= truth()['min_auc']

def test_feature_audit_excludes_forbidden_fields_and_keeps_required():
    audit=load_json(OUT/'feature_audit.json'); exp=truth()
    used=set(audit['used_features'])
    # All documented allowed predictors must appear by exact name.
    assert ALLOWED_NON_DERIVED.issubset(used)
    # At least one feature must aggregate pre-discharge RISK diagnoses.
    # Solver may name it freely; we match any column whose name contains "risk".
    assert any(re.search(r'risk', f, re.IGNORECASE) for f in used)
    assert set(exp['forbidden_features']).isdisjoint(used)
    assert set(exp['forbidden_features']).issuperset(set(audit['forbidden_features_removed']))
    assert {'encounter_metadata.csv','diagnosis_events.csv'}.issubset(set(audit['joined_sources']))

def test_model_card_documents_determinism_and_rows():
    card=load_json(OUT/'model_card.json')
    train_rows=len(read_csv(DATA/'train_events.csv'))
    hold_rows=len(read_csv(DATA/'holdout_events.csv'))
    assert card['reproducible'] is True
    assert card['training_rows']==train_rows and card['holdout_rows']==hold_rows
