import json
import pathlib

import pytest


@pytest.mark.workflow("Test EffectorP with C. truncatum subset")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())

    expected_keys = [
        "EffectorP.predictions",
        "EffectorP.effectors_fasta",
        "EffectorP.non_effectors_fasta",
    ]
    for key in expected_keys:
        assert key in outputs, f"Missing output key: {key}"


@pytest.mark.workflow("Test EffectorP with C. truncatum subset")
def test_predictions_has_all_sequences(workflow_dir):
    """predictions.tsv must have one row per input sequence (100)."""
    tsv = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "predictions",
        "predictions.tsv",
    )
    assert tsv.exists()

    lines = tsv.read_text().strip().splitlines()
    data_lines = [l for l in lines if not l.startswith("#")]
    assert len(data_lines) == 100, (
        f"Expected 100 prediction rows, got {len(data_lines)}"
    )


@pytest.mark.workflow("Test EffectorP with C. truncatum subset")
def test_predictions_has_header(workflow_dir):
    """predictions.tsv must contain the expected header columns."""
    tsv = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "predictions",
        "predictions.tsv",
    )
    assert tsv.exists()

    lines = tsv.read_text().strip().splitlines()
    header = [l for l in lines if l.startswith("# Identifier")][0]
    for col in ["Cytoplasmic effector", "Apoplastic effector", "Non-effector", "Prediction"]:
        assert col in header, f"Column '{col}' not found in header"


@pytest.mark.workflow("Test EffectorP with C. truncatum subset")
def test_effectors_fasta_not_empty(workflow_dir):
    """effectors.fasta must contain at least one predicted effector."""
    fasta = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "effectors_fasta",
        "effectors.fasta",
    )
    assert fasta.exists()

    content = fasta.read_text()
    assert content.startswith(">"), "FASTA should start with >"
    n_seqs = content.count(">")
    assert n_seqs > 0, "Expected at least one effector sequence"


@pytest.mark.workflow("Test EffectorP with C. truncatum subset")
def test_non_effectors_fasta_not_empty(workflow_dir):
    """non_effectors.fasta must contain at least one non-effector."""
    fasta = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "non_effectors_fasta",
        "non_effectors.fasta",
    )
    assert fasta.exists()

    content = fasta.read_text()
    assert content.startswith(">"), "FASTA should start with >"
    n_seqs = content.count(">")
    assert n_seqs > 0, "Expected at least one non-effector sequence"


@pytest.mark.workflow("Test EffectorP with C. truncatum subset")
def test_effector_plus_non_effector_equals_total(workflow_dir):
    """Sum of effectors + non-effectors must equal total input sequences (100)."""
    eff_fasta = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "effectors_fasta",
        "effectors.fasta",
    )
    non_eff_fasta = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "non_effectors_fasta",
        "non_effectors.fasta",
    )
    assert eff_fasta.exists()
    assert non_eff_fasta.exists()

    n_eff = eff_fasta.read_text().count(">")
    n_non = non_eff_fasta.read_text().count(">")
    assert n_eff + n_non == 100, (
        f"Expected 100 total sequences, got {n_eff} effectors + {n_non} non-effectors = {n_eff + n_non}"
    )
