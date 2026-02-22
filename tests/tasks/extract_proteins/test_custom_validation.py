import json
import pathlib

import pytest


@pytest.mark.workflow("Test ExtractProteins with mock data")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())
    assert "ExtractProteins.extracted_fasta" in outputs
    assert "ExtractProteins.interval_protein_map" in outputs


@pytest.mark.workflow("Test ExtractProteins with mock data")
def test_extracted_fasta_has_three_proteins(workflow_dir):
    """extracted_proteins.fasta must contain exactly 3 proteins."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "extracted_fasta", "extracted_proteins.fasta"
    )
    assert fasta.exists()

    headers = [l for l in fasta.read_text().splitlines() if l.startswith(">")]
    assert len(headers) == 3, f"Expected 3 proteins, got {len(headers)}"

    ids = {h.split()[0][1:] for h in headers}
    assert ids == {"XP_001.1", "XP_002.1", "XP_003.1"}


@pytest.mark.workflow("Test ExtractProteins with mock data")
def test_control_protein_excluded(workflow_dir):
    """XP_004.1 must not appear - its gene does not overlap any interval."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "extracted_fasta", "extracted_proteins.fasta"
    )
    assert fasta.exists()

    content = fasta.read_text()
    assert "XP_004.1" not in content


@pytest.mark.workflow("Test ExtractProteins with mock data")
def test_interval_protein_map_rows(workflow_dir):
    """interval_protein_map.tsv must have 3 data rows."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "interval_protein_map", "interval_protein_map.tsv"
    )
    assert tsv.exists()

    lines = [l for l in tsv.read_text().splitlines() if l.strip()]
    # 1 header + 3 data rows
    assert len(lines) == 4, f"Expected 4 lines (header + 3 rows), got {len(lines)}"


@pytest.mark.workflow("Test ExtractProteins with mock data")
def test_sequences_have_content(workflow_dir):
    """Each protein in the FASTA must have non-empty sequence data."""
    fasta = pathlib.Path(
        workflow_dir, "test-output", "out", "extracted_fasta", "extracted_proteins.fasta"
    )
    assert fasta.exists()

    lines = [l for l in fasta.read_text().splitlines() if l.strip()]
    for i, line in enumerate(lines):
        if line.startswith(">"):
            assert i + 1 < len(lines), f"Header at line {i} has no sequence"
            assert not lines[i + 1].startswith(">"), "Empty sequence found"
