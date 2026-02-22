import json
import pathlib

import pytest


@pytest.mark.workflow("Test ParseGff3ProteinMap with mock data")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())
    assert "ParseGff3ProteinMap.gene_protein_map" in outputs


@pytest.mark.workflow("Test ParseGff3ProteinMap with mock data")
def test_correct_number_of_mappings(workflow_dir):
    """Should find 4 gene-protein mappings (one per gene in mock GFF3)."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "gene_protein_map", "gene_protein_map.tsv"
    )
    assert tsv.exists()

    lines = [l for l in tsv.read_text().splitlines() if l.strip()]
    # 1 header + 4 data rows
    assert len(lines) == 5, f"Expected 5 lines (header + 4 rows), got {len(lines)}"


@pytest.mark.workflow("Test ParseGff3ProteinMap with mock data")
def test_header_columns(workflow_dir):
    """TSV header must have gene_id and protein_id columns."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "gene_protein_map", "gene_protein_map.tsv"
    )
    assert tsv.exists()

    header = tsv.read_text().splitlines()[0]
    assert header.split("\t") == ["gene_id", "protein_id"]


@pytest.mark.workflow("Test ParseGff3ProteinMap with mock data")
def test_all_expected_pairs_present(workflow_dir):
    """All 4 gene-protein pairs from mock GFF3 must be present."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "gene_protein_map", "gene_protein_map.tsv"
    )
    assert tsv.exists()

    lines = tsv.read_text().splitlines()[1:]  # skip header
    pairs = {tuple(l.split("\t")) for l in lines if l.strip()}

    expected = {
        ("gene-LOC001", "XP_001.1"),
        ("gene-LOC002", "XP_002.1"),
        ("gene-LOC003", "XP_003.1"),
        ("gene-LOC004", "XP_004.1"),
    }
    assert pairs == expected
