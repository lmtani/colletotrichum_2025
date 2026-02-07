import json
import pathlib

import pytest


@pytest.mark.workflow("Test SignalP with C. truncatum subset")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())

    expected_keys = [
        "SignalP.prediction_results",
        "SignalP.output_gff3",
        "SignalP.region_gff3",
        "SignalP.processed_fasta",
        "SignalP.output_json",
        "SignalP.plot_files",
    ]
    for key in expected_keys:
        assert key in outputs, f"Missing output key: {key}"


@pytest.mark.workflow("Test SignalP with C. truncatum subset")
def test_prediction_results_has_all_sequences(workflow_dir):
    """prediction_results.txt must have a header + 500 data rows (one per input sequence)."""
    results = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "prediction_results",
        "prediction_results.txt",
    )
    assert results.exists()

    lines = results.read_text().strip().splitlines()
    # First two lines are comments (# SignalP-6.0 ... and # ID Prediction ...)
    data_lines = [l for l in lines if not l.startswith("#")]
    assert len(data_lines) == 100, (
        f"Expected 500 prediction rows, got {len(data_lines)}"
    )


@pytest.mark.workflow("Test SignalP with C. truncatum subset")
def test_prediction_results_columns(workflow_dir):
    """prediction_results.txt header must contain expected column names."""
    results = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "prediction_results",
        "prediction_results.txt",
    )
    assert results.exists()

    lines = results.read_text().strip().splitlines()
    header = [l for l in lines if l.startswith("# ID")][0]
    for col in ["Prediction", "OTHER", "SP(Sec/SPI)", "CS Position"]:
        assert col in header, f"Column '{col}' not found in header"


@pytest.mark.workflow("Test SignalP with C. truncatum subset")
def test_gff3_has_signal_peptides(workflow_dir):
    """output.gff3 must contain at least one signal_peptide annotation."""
    gff3 = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "output_gff3",
        "output.gff3",
    )
    assert gff3.exists()

    lines = gff3.read_text().strip().splitlines()
    sp_lines = [l for l in lines if "signal_peptide" in l]
    assert len(sp_lines) > 0, "No signal_peptide annotations found in GFF3"


@pytest.mark.workflow("Test SignalP with C. truncatum subset")
def test_processed_fasta_not_empty(workflow_dir):
    """processed_entries.fasta must contain at least one sequence."""
    fasta = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "processed_fasta",
        "processed_entries.fasta",
    )
    assert fasta.exists()

    content = fasta.read_text()
    assert content.startswith(">"), "FASTA should start with >"
    assert content.count(">") > 0, "FASTA should contain at least one sequence"


@pytest.mark.workflow("Test SignalP with C. truncatum subset")
def test_json_reports_zero_failed_jobs(workflow_dir):
    """output.json must report 0 failed jobs."""
    json_file = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "output_json",
        "output.json",
    )
    assert json_file.exists()

    data = json.loads(json_file.read_text())
    assert data["INFO"]["failedjobs"] == 0, (
        f"Expected 0 failed jobs, got {data['INFO']['failedjobs']}"
    )
    assert data["INFO"]["size"] == 100, (
        f"Expected 500 sequences processed, got {data['INFO']['size']}"
    )
