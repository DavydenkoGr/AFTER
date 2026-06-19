import json
import os


# ─── Helper loaders ───────────────────────────────────────────────────────────

def load_json(filename):
    with open(filename, encoding="utf-8") as f:
        return json.load(f)


def load_txt(filename):
    with open(filename, encoding="utf-8") as f:
        return f.read()


# ─── File existence tests ─────────────────────────────────────────────────────

def test_prompt_template_json_exists():
    assert os.path.isfile("output/prompt_template.json"), "prompt_template.json not found"


def test_prompt_template_txt_exists():
    assert os.path.isfile("output/prompt_template.txt"), "prompt_template.txt not found"


def test_validation_report_json_exists():
    assert os.path.isfile("output/validation_report.json"), "validation_report.json not found"


# ─── prompt_template.json structure tests ────────────────────────────────────

def test_json_has_required_top_level_keys():
    data = load_json("output/prompt_template.json")
    for key in ("system_prompt", "few_shot_examples", "user_template", "metadata"):
        assert key in data, f"Missing key '{key}' in prompt_template.json"


def test_json_system_prompt_is_string():
    data = load_json("output/prompt_template.json")
    assert isinstance(data["system_prompt"], str)
    assert len(data["system_prompt"]) > 0


def test_json_system_prompt_contains_format_marker():
    data = load_json("output/prompt_template.json")
    assert "FORMAT:" in data["system_prompt"], \
        "system_prompt must contain the string 'FORMAT:'"


def test_json_few_shot_examples_is_list():
    data = load_json("output/prompt_template.json")
    assert isinstance(data["few_shot_examples"], list)


def test_json_exactly_three_examples():
    data = load_json("output/prompt_template.json")
    assert len(data["few_shot_examples"]) == 3, \
        f"Expected exactly 3 examples, got {len(data['few_shot_examples'])}"


def test_json_each_example_has_required_fields():
    data = load_json("output/prompt_template.json")
    for i, ex in enumerate(data["few_shot_examples"]):
        for field in ("input", "reasoning", "answer"):
            assert field in ex, f"Example {i} missing field '{field}'"


def test_json_all_examples_have_nonempty_reasoning():
    data = load_json("output/prompt_template.json")
    for i, ex in enumerate(data["few_shot_examples"]):
        assert ex["reasoning"].strip(), \
            f"Example {i} has an empty reasoning trace"


def test_json_user_template_contains_placeholder():
    data = load_json("output/prompt_template.json")
    assert "{input}" in data["user_template"], \
        "user_template must contain the placeholder '{input}'"


def test_json_metadata_has_example_count():
    data = load_json("output/prompt_template.json")
    assert "example_count" in data["metadata"]
    assert data["metadata"]["example_count"] == 3


def test_json_metadata_has_validated_field():
    data = load_json("output/prompt_template.json")
    assert "validated" in data["metadata"]
    assert isinstance(data["metadata"]["validated"], bool)


def test_json_metadata_validated_is_true_for_valid_scenario():
    data = load_json("output/prompt_template.json")
    assert data["metadata"]["validated"] is True


# ─── prompt_template.txt structure tests ─────────────────────────────────────

def test_txt_contains_system_prompt_header():
    content = load_txt("output/prompt_template.txt")
    assert "## System Prompt" in content


def test_txt_contains_user_template_header():
    content = load_txt("output/prompt_template.txt")
    assert "## User Template" in content


def test_txt_contains_format_marker():
    content = load_txt("output/prompt_template.txt")
    assert "FORMAT:" in content


def test_txt_contains_q_labels():
    content = load_txt("output/prompt_template.txt")
    q_count = content.count("\nQ:")
    assert q_count >= 3, f"Expected at least 3 'Q:' labels, found {q_count}"


def test_txt_contains_reasoning_labels():
    content = load_txt("output/prompt_template.txt")
    r_count = content.count("Reasoning:")
    assert r_count >= 3, f"Expected at least 3 'Reasoning:' labels, found {r_count}"


def test_txt_contains_answer_labels():
    content = load_txt("output/prompt_template.txt")
    a_count = content.count("Answer:")
    assert a_count >= 3, f"Expected at least 3 'Answer:' labels, found {a_count}"


def test_txt_user_template_contains_placeholder():
    content = load_txt("output/prompt_template.txt")
    assert "{input}" in content


# ─── validation_report.json tests ────────────────────────────────────────────

def test_validation_report_has_both_scenarios():
    report = load_json("output/validation_report.json")
    assert "valid_scenario" in report
    assert "invalid_scenario" in report


def test_valid_scenario_passed_is_true():
    report = load_json("output/validation_report.json")
    assert report["valid_scenario"]["passed"] is True


def test_valid_scenario_errors_is_empty():
    report = load_json("output/validation_report.json")
    assert report["valid_scenario"]["errors"] == []


def test_invalid_scenario_passed_is_false():
    report = load_json("output/validation_report.json")
    assert report["invalid_scenario"]["passed"] is False


def test_invalid_scenario_has_at_least_one_error():
    report = load_json("output/validation_report.json")
    errors = report["invalid_scenario"]["errors"]
    assert isinstance(errors, list)
    assert len(errors) >= 1, "Invalid scenario should report at least 1 error"


def test_invalid_scenario_errors_are_strings():
    report = load_json("output/validation_report.json")
    for err in report["invalid_scenario"]["errors"]:
        assert isinstance(err, str) and len(err) > 0


# ─── Ordering / integrity test ────────────────────────────────────────────────

def test_json_examples_order_preserved():
    """The first example in the JSON should appear before the last in the txt."""
    data = load_json("output/prompt_template.json")
    content = load_txt("output/prompt_template.txt")
    first_input = data["few_shot_examples"][0]["input"]
    last_input = data["few_shot_examples"][-1]["input"]
    pos_first = content.find(first_input)
    pos_last = content.find(last_input)
    assert pos_first != -1, "First example input not found in txt"
    assert pos_last != -1, "Last example input not found in txt"
    assert pos_first < pos_last, "Examples are not in original order in txt"

