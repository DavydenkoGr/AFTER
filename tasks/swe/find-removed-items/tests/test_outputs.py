import json
import os


def load_output():
    with open("output/removed_items.json") as f:
        return json.load(f)



def test_output_file_created():
    assert os.path.exists("output/removed_items.json")


def test_output_is_valid_json():
    data = load_output()
    assert isinstance(data, list)


def test_output_records_have_required_keys():
    data = load_output()
    for item in data:
        assert "id" in item
        assert "name" in item
        assert "value" in item


def test_default_sample_removed_ids():
    """The default sample removes ids 2, 4, 6 (not in new_records)."""
    data = load_output()
    removed_ids = {item["id"] for item in data}
    assert removed_ids == {2, 4, 6}


def test_default_sample_count_is_three():
    data = load_output()
    assert len(data) == 3


def test_default_sample_names():
    data = load_output()
    removed_names = {item["name"] for item in data}
    assert removed_names == {"beta", "delta", "zeta"}


def test_default_sample_values():
    data = load_output()
    removed_values = {item["value"] for item in data}
    assert removed_values == {20.0, 40.0, 60.0}
