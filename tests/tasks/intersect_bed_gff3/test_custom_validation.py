import json
import pathlib

import pytest


@pytest.mark.workflow("Test IntersectBedGff3 with mock data")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())
    assert "IntersectBedGff3.overlapping_genes" in outputs


@pytest.mark.workflow("Test IntersectBedGff3 with mock data")
def test_correct_number_of_overlaps(workflow_dir):
    """Should find exactly 3 gene-interval overlaps."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "overlapping_genes", "overlapping_genes.tsv"
    )
    assert tsv.exists()

    lines = [l for l in tsv.read_text().splitlines() if l.strip()]
    # 1 header + 3 data rows
    assert len(lines) == 4, f"Expected 4 lines (header + 3 rows), got {len(lines)}"


@pytest.mark.workflow("Test IntersectBedGff3 with mock data")
def test_header_columns(workflow_dir):
    """TSV header must have the expected columns."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "overlapping_genes", "overlapping_genes.tsv"
    )
    assert tsv.exists()

    header = tsv.read_text().splitlines()[0]
    expected_cols = [
        "interval_chrom", "interval_start", "interval_end",
        "gff3_seqid", "gene_start", "gene_end", "gene_strand", "gene_id",
    ]
    assert header.split("\t") == expected_cols


@pytest.mark.workflow("Test IntersectBedGff3 with mock data")
def test_no_overlap_gene_excluded(workflow_dir):
    """gene-LOC004 (scaffold_2:15000-20000) must not appear - no interval overlaps it."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "overlapping_genes", "overlapping_genes.tsv"
    )
    assert tsv.exists()

    content = tsv.read_text()
    assert "gene-LOC004" not in content


@pytest.mark.workflow("Test IntersectBedGff3 with mock data")
def test_interval_coordinates_preserved(workflow_dir):
    """Interval coordinates from BED must be preserved in output."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "overlapping_genes", "overlapping_genes.tsv"
    )
    assert tsv.exists()

    lines = tsv.read_text().splitlines()[1:]  # skip header
    intervals = {(l.split("\t")[0], l.split("\t")[1], l.split("\t")[2]) for l in lines}
    assert ("scaffold_1", "1000", "5000") in intervals
    assert ("scaffold_1", "8000", "12000") in intervals
    assert ("scaffold_2", "3000", "7000") in intervals
