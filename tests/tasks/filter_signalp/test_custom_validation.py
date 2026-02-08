import json
import pathlib

import pytest


@pytest.mark.workflow("Test FilterSignalP with mock data")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())
    assert "FilterSignalP.secretome_fasta" in outputs


@pytest.mark.workflow("Test FilterSignalP with mock data")
def test_secretome_has_only_sp_sequences(workflow_dir):
    """secretome.fasta must contain only sequences predicted as SP."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "secretome_fasta", "secretome.fasta"
    )
    assert fasta.exists()

    content = fasta.read_text()
    headers = [l for l in content.splitlines() if l.startswith(">")]
    assert len(headers) == 2, f"Expected 2 SP sequences, got {len(headers)}"

    ids = {h.split()[0][1:] for h in headers}
    assert ids == {"XP_036586291.1", "XP_036586208.1"}


@pytest.mark.workflow("Test FilterSignalP with mock data")
def test_secretome_excludes_non_sp(workflow_dir):
    """secretome.fasta must not contain sequences predicted as OTHER."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "secretome_fasta", "secretome.fasta"
    )
    assert fasta.exists()

    content = fasta.read_text()
    for excluded_id in ["XP_036584618.1", "XP_036575966.1", "XP_036578154.1"]:
        assert excluded_id not in content, f"{excluded_id} should not be in secretome"


@pytest.mark.workflow("Test FilterSignalP with mock data")
def test_secretome_preserves_full_headers(workflow_dir):
    """secretome.fasta must preserve full FASTA headers including descriptions."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "secretome_fasta", "secretome.fasta"
    )
    assert fasta.exists()

    content = fasta.read_text()
    assert "CHCH domain-containing protein" in content
    assert "Colletotrichum truncatum" in content


@pytest.mark.workflow("Test FilterSignalP with mock data")
def test_secretome_has_sequences(workflow_dir):
    """Each header in secretome.fasta must be followed by sequence data."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "secretome_fasta", "secretome.fasta"
    )
    assert fasta.exists()

    lines = [l for l in fasta.read_text().splitlines() if l.strip()]
    for i, line in enumerate(lines):
        if line.startswith(">"):
            assert i + 1 < len(lines), f"Header at line {i} has no sequence"
            assert not lines[i + 1].startswith(">"), "Empty sequence found"
