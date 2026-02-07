import json
import pathlib

import pytest


@pytest.mark.workflow("Test TMHMM with C. truncatum subset")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())

    expected_keys = [
        "TMHMM.long_output",
        "TMHMM.short_output",
    ]
    for key in expected_keys:
        assert key in outputs, f"Missing output key: {key}"


@pytest.mark.workflow("Test TMHMM with C. truncatum subset")
def test_short_output_has_all_sequences(workflow_dir):
    """short_output must have exactly one line per input sequence (100)."""
    short_file = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "short_output",
        "tmhmm_short.txt",
    )
    assert short_file.exists()

    lines = short_file.read_text().strip().splitlines()
    assert len(lines) == 100, (
        f"Expected 100 prediction rows, got {len(lines)}"
    )


@pytest.mark.workflow("Test TMHMM with C. truncatum subset")
def test_short_output_columns(workflow_dir):
    """Each line in short_output must contain expected tab-separated fields."""
    short_file = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "short_output",
        "tmhmm_short.txt",
    )
    assert short_file.exists()

    lines = short_file.read_text().strip().splitlines()
    for line in lines[:5]:
        for field in ["len=", "ExpAA=", "First60=", "PredHel=", "Topology="]:
            assert field in line, f"Field '{field}' not found in line: {line}"


@pytest.mark.workflow("Test TMHMM with C. truncatum subset")
def test_long_output_has_all_sequences(workflow_dir):
    """long_output must contain a Length comment for each input sequence."""
    long_file = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "long_output",
        "tmhmm_long.txt",
    )
    assert long_file.exists()

    lines = long_file.read_text().strip().splitlines()
    length_lines = [l for l in lines if "Length:" in l]
    assert len(length_lines) == 100, (
        f"Expected 100 sequences with Length info, got {len(length_lines)}"
    )


@pytest.mark.workflow("Test TMHMM with C. truncatum subset")
def test_long_output_has_tmhelix_predictions(workflow_dir):
    """long_output must contain at least one TMhelix prediction."""
    long_file = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "long_output",
        "tmhmm_long.txt",
    )
    assert long_file.exists()

    content = long_file.read_text()
    assert "TMhelix" in content, "No TMhelix predictions found in long output"


@pytest.mark.workflow("Test TMHMM with C. truncatum subset")
def test_short_output_has_tm_proteins(workflow_dir):
    """At least one protein should have PredHel > 0."""
    short_file = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "short_output",
        "tmhmm_short.txt",
    )
    assert short_file.exists()

    lines = short_file.read_text().strip().splitlines()
    tm_proteins = []
    for line in lines:
        for field in line.split("\t"):
            if field.startswith("PredHel="):
                n = int(field.split("=")[1])
                if n > 0:
                    tm_proteins.append(line.split("\t")[0])
    assert len(tm_proteins) > 0, "No transmembrane proteins found"
