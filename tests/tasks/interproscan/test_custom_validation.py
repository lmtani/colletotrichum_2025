import json
import pathlib

import pytest


@pytest.mark.workflow("Test InterProScan with C. truncatum subset")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())

    expected_keys = [
        "InterProScan.output_tsv",
        "InterProScan.output_gff3",
        "InterProScan.output_json",
    ]
    for key in expected_keys:
        assert key in outputs, f"Missing output key: {key}"


@pytest.mark.workflow("Test InterProScan with C. truncatum subset")
def test_tsv_has_results(workflow_dir):
    """output.tsv must contain tab-separated annotation rows."""
    tsv = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "output_tsv",
        "interproscan_output.tsv",
    )
    assert tsv.exists()

    lines = tsv.read_text().strip().splitlines()
    assert len(lines) > 0, "TSV output is empty"
    # Each TSV line should have at least 11 columns (InterProScan standard)
    for line in lines[:5]:
        cols = line.split("\t")
        assert len(cols) >= 11, (
            f"Expected at least 11 TSV columns, got {len(cols)}"
        )


@pytest.mark.workflow("Test InterProScan with C. truncatum subset")
def test_tsv_has_known_databases(workflow_dir):
    """output.tsv must contain hits from common analysis databases."""
    tsv = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "output_tsv",
        "interproscan_output.tsv",
    )
    assert tsv.exists()

    content = tsv.read_text()
    # InterProScan 5.77 runs multiple analyses; at least some should appear
    found_dbs = []
    known_dbs = ["Pfam", "PANTHER", "CDD", "Gene3D", "SUPERFAMILY"]
    for db in known_dbs:
        if db in content:
            found_dbs.append(db)
    assert len(found_dbs) >= 2, (
        f"Expected hits from at least 2 databases, found: {found_dbs}"
    )


@pytest.mark.workflow("Test InterProScan with C. truncatum subset")
def test_gff3_has_annotations(workflow_dir):
    """output.gff3 must contain protein match annotations."""
    gff3 = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "output_gff3",
        "interproscan_output.gff3",
    )
    assert gff3.exists()

    lines = gff3.read_text().strip().splitlines()
    data_lines = [l for l in lines if not l.startswith("#") and l.strip()]
    assert len(data_lines) > 0, "GFF3 has no annotation lines"


@pytest.mark.workflow("Test InterProScan with C. truncatum subset")
def test_json_structure(workflow_dir):
    """output.json must be valid JSON with a results array."""
    json_file = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "output_json",
        "interproscan_output.json",
    )
    assert json_file.exists()

    data = json.loads(json_file.read_text())
    assert "results" in data, "JSON missing 'results' key"
    assert len(data["results"]) > 0, "JSON results array is empty"


@pytest.mark.workflow("Test InterProScan with C. truncatum subset")
def test_json_has_go_terms(workflow_dir):
    """output.json should contain GO term annotations (--goterms was enabled)."""
    json_file = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "output_json",
        "interproscan_output.json",
    )
    assert json_file.exists()

    content = json_file.read_text()
    assert "GO:" in content, "No GO term annotations found in JSON output"
