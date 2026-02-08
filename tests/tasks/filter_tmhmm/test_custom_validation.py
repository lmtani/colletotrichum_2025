import json
import pathlib

import pytest


@pytest.mark.workflow("Test FilterTMHMM with mock data")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())
    assert "FilterTMHMM.filtered_fasta" in outputs


@pytest.mark.workflow("Test FilterTMHMM with mock data")
def test_keeps_sequences_without_tm(workflow_dir):
    """Sequences with PredHel=0 must be kept."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "filtered_fasta", "no_tm.fasta"
    )
    assert fasta.exists()

    content = fasta.read_text()
    # XP_036584618.1, XP_036575966.1, XP_036586208.1 have PredHel=0
    for kept_id in ["XP_036584618.1", "XP_036575966.1", "XP_036586208.1"]:
        assert kept_id in content, f"{kept_id} (PredHel=0) should be in output"


@pytest.mark.workflow("Test FilterTMHMM with mock data")
def test_keeps_tm_within_sp_region(workflow_dir):
    """Sequences with TM domains entirely within SP region (<=sp_max_end) must be kept."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "filtered_fasta", "no_tm.fasta"
    )
    assert fasta.exists()

    content = fasta.read_text()
    # XP_036586291.1 has PredHel=1 with Topology=o5-27i (end=27, within sp_max_end=70)
    assert "XP_036586291.1" in content, (
        "XP_036586291.1 (TM within SP region) should be kept"
    )


@pytest.mark.workflow("Test FilterTMHMM with mock data")
def test_removes_tm_outside_sp_region(workflow_dir):
    """Sequences with TM domains outside SP region must be removed."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "filtered_fasta", "no_tm.fasta"
    )
    assert fasta.exists()

    content = fasta.read_text()
    # XP_036578154.1 has PredHel=2 with Topology=o10-32i80-102o (end=102, outside sp_max_end=70)
    assert "XP_036578154.1" not in content, (
        "XP_036578154.1 (TM outside SP region) should be removed"
    )


@pytest.mark.workflow("Test FilterTMHMM with mock data")
def test_correct_sequence_count(workflow_dir):
    """Output must have exactly 4 sequences (3 no-TM + 1 TM-in-SP-region)."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "filtered_fasta", "no_tm.fasta"
    )
    assert fasta.exists()

    headers = [l for l in fasta.read_text().splitlines() if l.startswith(">")]
    assert len(headers) == 4, f"Expected 4 sequences, got {len(headers)}"
