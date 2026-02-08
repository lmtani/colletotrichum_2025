import json
import pathlib

import pytest


@pytest.mark.workflow("Test FilterPredGPI with mock data")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())
    assert "FilterPredGPI.filtered_fasta" in outputs


@pytest.mark.workflow("Test FilterPredGPI with mock data")
def test_removes_gpi_anchored_sequences(workflow_dir):
    """Sequences with GPI-anchor must be excluded."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "filtered_fasta", "no_gpi.fasta"
    )
    assert fasta.exists()

    content = fasta.read_text()
    # XP_036586291.1 has a GPI-anchor prediction
    assert "XP_036586291.1" not in content, (
        "XP_036586291.1 (GPI-anchored) should be removed"
    )


@pytest.mark.workflow("Test FilterPredGPI with mock data")
def test_keeps_non_gpi_sequences(workflow_dir):
    """Sequences without GPI-anchor must be kept."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "filtered_fasta", "no_gpi.fasta"
    )
    assert fasta.exists()

    content = fasta.read_text()
    for kept_id in [
        "XP_036584618.1",
        "XP_036575966.1",
        "XP_036578154.1",
        "XP_036586208.1",
    ]:
        assert kept_id in content, f"{kept_id} (no GPI) should be in output"


@pytest.mark.workflow("Test FilterPredGPI with mock data")
def test_correct_sequence_count(workflow_dir):
    """Output must have exactly 4 sequences (5 input - 1 GPI-anchored)."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "filtered_fasta", "no_gpi.fasta"
    )
    assert fasta.exists()

    headers = [l for l in fasta.read_text().splitlines() if l.startswith(">")]
    assert len(headers) == 4, f"Expected 4 sequences, got {len(headers)}"


@pytest.mark.workflow("Test FilterPredGPI with mock data")
def test_preserves_full_headers(workflow_dir):
    """Output FASTA must preserve full headers including descriptions."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "filtered_fasta", "no_gpi.fasta"
    )
    assert fasta.exists()

    content = fasta.read_text()
    assert "Colletotrichum truncatum" in content
    assert "histone H3" in content
