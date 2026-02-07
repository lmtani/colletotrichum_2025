import json
import pathlib

import pytest


@pytest.mark.workflow("Test PredGPI with C. truncatum subset")
def test_outputs_json_has_all_keys(workflow_dir):
    outputs = json.loads(
        pathlib.Path(workflow_dir, "test-output", "outputs.json").read_text()
    )
    assert "PredGPI.gpi_results" in outputs


@pytest.mark.workflow("Test PredGPI with C. truncatum subset")
def test_gff3_has_all_sequences(workflow_dir):
    gff3 = pathlib.Path(
        workflow_dir, "test-output", "out", "gpi_results", "gpi_results.gff3"
    )
    lines = [l for l in gff3.read_text().splitlines() if l and not l.startswith("#")]
    chain_lines = [l for l in lines if "\tChain\t" in l]
    assert len(chain_lines) >= 90, f"Expected at least 90 Chain lines, got {len(chain_lines)}"


@pytest.mark.workflow("Test PredGPI with C. truncatum subset")
def test_gff3_has_gpi_predictions(workflow_dir):
    gff3 = pathlib.Path(
        workflow_dir, "test-output", "out", "gpi_results", "gpi_results.gff3"
    )
    lines = [l for l in gff3.read_text().splitlines() if l and not l.startswith("#")]
    gpi_lines = [l for l in lines if "\tGPI-anchor\t" in l]
    assert len(gpi_lines) >= 1, "Expected at least 1 GPI-anchor prediction"


@pytest.mark.workflow("Test PredGPI with C. truncatum subset")
def test_gff3_line_format(workflow_dir):
    gff3 = pathlib.Path(
        workflow_dir, "test-output", "out", "gpi_results", "gpi_results.gff3"
    )
    lines = [l for l in gff3.read_text().splitlines() if l and not l.startswith("#")]
    assert len(lines) > 0, "GFF3 file is empty"
    for line in lines:
        fields = line.split("\t")
        assert len(fields) == 9, f"Expected 9 GFF3 fields, got {len(fields)}: {line}"
        assert fields[1] == "PredGPI", f"Source should be PredGPI, got {fields[1]}"
        assert fields[2] in (
            "Chain",
            "GPI-anchor",
        ), f"Feature should be Chain or GPI-anchor, got {fields[2]}"
