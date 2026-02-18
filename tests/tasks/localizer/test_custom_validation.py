import json
import pathlib

import pytest


@pytest.mark.workflow("Test Localizer with C. truncatum subset")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs = json.loads(
        pathlib.Path(workflow_dir, "test-output", "outputs.json").read_text()
    )
    assert "Localizer.predictions" in outputs


@pytest.mark.workflow("Test Localizer with C. truncatum subset")
def test_predictions_has_all_sequences(workflow_dir):
    """results.txt must report 100 proteins analyzed."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "predictions", "results.txt"
    )
    content = tsv.read_text()
    assert "# Proteins analyzed: 100" in content


@pytest.mark.workflow("Test Localizer with C. truncatum subset")
def test_predictions_has_header(workflow_dir):
    """results.txt must contain the expected header columns."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "predictions", "results.txt"
    )
    content = tsv.read_text()
    for col in ["Identifier", "Chloroplast", "Mitochondria", "Nucleus"]:
        assert col in content


@pytest.mark.workflow("Test Localizer with C. truncatum subset")
def test_at_least_one_localization_predicted(workflow_dir):
    """At least one protein should have a predicted localization."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "predictions", "results.txt"
    )
    lines = tsv.read_text().strip().splitlines()
    data_lines = [
        l
        for l in lines
        if l.strip()
        and not l.startswith("#")
        and not l.startswith("Identifier")
    ]
    has_prediction = any("\tY" in l for l in data_lines)
    assert has_prediction, "Expected at least one Y prediction in results"
