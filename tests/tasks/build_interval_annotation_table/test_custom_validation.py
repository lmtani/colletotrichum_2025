import json
import pathlib

import pytest


@pytest.mark.workflow("Test BuildIntervalAnnotationTable with mock data")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())
    assert "BuildIntervalAnnotationTable.interval_annotations" in outputs


@pytest.mark.workflow("Test BuildIntervalAnnotationTable with mock data")
def test_correct_number_of_rows(workflow_dir):
    """Should have 3 data rows (one per interval-protein pair)."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "interval_annotations",
        "interval_annotations.tsv",
    )
    assert tsv.exists()

    lines = [l for l in tsv.read_text().splitlines() if l.strip()]
    # 1 header + 3 data rows
    assert len(lines) == 4, f"Expected 4 lines (header + 3 rows), got {len(lines)}"


@pytest.mark.workflow("Test BuildIntervalAnnotationTable with mock data")
def test_header_columns(workflow_dir):
    """TSV header must have all expected columns."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "interval_annotations",
        "interval_annotations.tsv",
    )
    assert tsv.exists()

    header = tsv.read_text().splitlines()[0]
    expected_cols = [
        "interval_chrom", "interval_start", "interval_end", "gene_id", "protein_id",
        "protein_length", "interproscan_domains", "go_terms", "description",
    ]
    assert header.split("\t") == expected_cols


@pytest.mark.workflow("Test BuildIntervalAnnotationTable with mock data")
def test_protein_lengths(workflow_dir):
    """Protein lengths must be computed correctly from FASTA sequences."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "interval_annotations",
        "interval_annotations.tsv",
    )
    assert tsv.exists()

    lines = tsv.read_text().splitlines()[1:]  # skip header
    rows = {l.split("\t")[4]: l.split("\t") for l in lines if l.strip()}

    # XP_001.1: MKLVFASTLQEPRVNLQGHSAVMRCFDE = 28 aa
    assert int(rows["XP_001.1"][5]) == 28
    # XP_002.1: MGTPQKALNYDCESVFHWRIKGTMQECDA = 29 aa
    assert int(rows["XP_002.1"][5]) == 29
    # XP_003.1: MQRVFCDELIVHSGTANKCPMYECWHRFD = 29 aa
    assert int(rows["XP_003.1"][5]) == 29


@pytest.mark.workflow("Test BuildIntervalAnnotationTable with mock data")
def test_interproscan_domains_and_go(workflow_dir):
    """InterProScan domains and GO terms must be aggregated correctly."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "interval_annotations",
        "interval_annotations.tsv",
    )
    assert tsv.exists()

    lines = tsv.read_text().splitlines()[1:]
    rows = {l.split("\t")[4]: l.split("\t") for l in lines if l.strip()}

    # XP_001.1: Pfam:PF00188 (CAP domain), GO:0005576
    assert "Pfam:PF00188" in rows["XP_001.1"][6]
    assert "GO:0005576" in rows["XP_001.1"][7]

    # XP_002.1: Pfam:PF00069 (Protein kinase domain), GO:0004672 and GO:0006468
    assert "Pfam:PF00069" in rows["XP_002.1"][6]
    assert "GO:0004672" in rows["XP_002.1"][7]
    assert "GO:0006468" in rows["XP_002.1"][7]

    # XP_003.1: SUPERFAMILY:SSF51126, GO:0003824
    assert "SUPERFAMILY:SSF51126" in rows["XP_003.1"][6]
    assert "GO:0003824" in rows["XP_003.1"][7]


@pytest.mark.workflow("Test BuildIntervalAnnotationTable with mock data")
def test_descriptions_from_fasta_headers(workflow_dir):
    """Protein descriptions must come from FASTA headers."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "interval_annotations",
        "interval_annotations.tsv",
    )
    assert tsv.exists()

    lines = tsv.read_text().splitlines()[1:]
    rows = {l.split("\t")[4]: l.split("\t") for l in lines if l.strip()}

    assert rows["XP_001.1"][8] == "hypothetical protein LOC001"
    assert rows["XP_002.1"][8] == "kinase domain-containing protein LOC002"
    assert rows["XP_003.1"][8] == "secreted effector candidate LOC003"
