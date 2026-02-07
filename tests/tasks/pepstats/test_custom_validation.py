import json
import pathlib
import re

import pytest


@pytest.mark.workflow("Test Pepstats with C. truncatum subset")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())

    expected_keys = [
        "Pepstats.composition_stats",
        "Pepstats.small_cysteine_rich",
    ]
    for key in expected_keys:
        assert key in outputs, f"Missing output key: {key}"


@pytest.mark.workflow("Test Pepstats with C. truncatum subset")
def test_composition_stats_has_all_sequences(workflow_dir):
    """composition_stats.txt must have one PEPSTATS block per input sequence (100)."""
    stats = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "composition_stats",
        "composition_stats.txt",
    )
    assert stats.exists()

    content = stats.read_text()
    blocks = re.findall(r"^PEPSTATS of ", content, re.MULTILINE)
    assert len(blocks) == 100, (
        f"Expected 100 PEPSTATS blocks, got {len(blocks)}"
    )


@pytest.mark.workflow("Test Pepstats with C. truncatum subset")
def test_composition_stats_has_cysteine_entries(workflow_dir):
    """Each PEPSTATS block must contain a C = Cys line."""
    stats = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "composition_stats",
        "composition_stats.txt",
    )
    assert stats.exists()

    content = stats.read_text()
    cys_lines = re.findall(r"^C = Cys", content, re.MULTILINE)
    assert len(cys_lines) == 100, (
        f"Expected 100 cysteine lines, got {len(cys_lines)}"
    )


@pytest.mark.workflow("Test Pepstats with C. truncatum subset")
def test_filtered_fasta_not_empty(workflow_dir):
    """small_cysteine_rich.fasta must contain at least one sequence."""
    fasta = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "small_cysteine_rich",
        "small_cysteine_rich.fasta",
    )
    assert fasta.exists()

    content = fasta.read_text()
    n_seqs = content.count(">")
    assert n_seqs > 0, "Expected at least one small cysteine-rich protein"


@pytest.mark.workflow("Test Pepstats with C. truncatum subset")
def test_filtered_fasta_sequences_are_small_cysteine_rich(workflow_dir):
    """Every sequence in small_cysteine_rich.fasta must meet all 3 SCRP criteria."""
    fasta = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "small_cysteine_rich",
        "small_cysteine_rich.fasta",
    )
    assert fasta.exists()

    # Parse filtered FASTA sequences
    sequences = {}
    current_id = None
    current_seq = []

    for line in fasta.read_text().splitlines():
        if line.startswith(">"):
            if current_id is not None:
                sequences[current_id] = "".join(current_seq)
            current_id = line[1:].split()[0]
            current_seq = []
        else:
            current_seq.append(line.strip())

    if current_id is not None:
        sequences[current_id] = "".join(current_seq)

    assert len(sequences) > 0, "No sequences found in filtered FASTA"

    # Validate each sequence meets SCRP criteria
    for seq_id, seq in sequences.items():
        length = len(seq)
        cys_count = seq.upper().count("C")
        cys_pct = (cys_count / length * 100) if length > 0 else 0.0

        assert length <= 300, (
            f"{seq_id}: length {length} exceeds max 300"
        )
        assert cys_count >= 4, (
            f"{seq_id}: cysteine count {cys_count} below min 4"
        )
        assert cys_pct >= 2.0, (
            f"{seq_id}: cysteine % {cys_pct:.2f} below min 2.0%"
        )
