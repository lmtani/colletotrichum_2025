import json
import pathlib

import pytest


def _read_evidence_table(workflow_dir):
    """Read and parse evidence_table.tsv into list of dicts."""
    tsv = pathlib.Path(
        workflow_dir, "test-output", "out", "evidence_table", "evidence_table.tsv"
    )
    assert tsv.exists(), "evidence_table.tsv not found"
    lines = tsv.read_text().strip().splitlines()
    header = lines[0].split("\t")
    n_cols = len(header)
    rows = []
    for line in lines[1:]:
        fields = line.split("\t")
        # Pad missing trailing empty fields
        while len(fields) < n_cols:
            fields.append("")
        rows.append(dict(zip(header, fields)))
    return header, rows


@pytest.mark.workflow("Test CollectEvidences with mock data")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())
    assert "CollectEvidences.evidence_table" in outputs


@pytest.mark.workflow("Test CollectEvidences with mock data")
def test_header_has_expected_columns(workflow_dir):
    """evidence_table.tsv must have exactly 12 columns."""
    header, _ = _read_evidence_table(workflow_dir)
    expected = [
        "protein_id",
        "orthogroup",
        "lineage_category",
        "n_species_in_og",
        "effectorp_prediction",
        "effectorp_cytoplasmic",
        "effectorp_apoplastic",
        "is_scrp",
        "interproscan_domains",
        "protein_length",
        "cysteine_count",
        "priority_score",
    ]
    assert header == expected


@pytest.mark.workflow("Test CollectEvidences with mock data")
def test_row_count_matches_secretome(workflow_dir):
    """Number of rows must match number of proteins in candidate_secretome."""
    _, rows = _read_evidence_table(workflow_dir)
    assert len(rows) == 4, f"Expected 4 rows, got {len(rows)}"


@pytest.mark.workflow("Test CollectEvidences with mock data")
def test_broadly_shared_protein(workflow_dir):
    """PROT001 is in OG with all 5 species -> broadly_shared."""
    _, rows = _read_evidence_table(workflow_dir)
    prot001 = [r for r in rows if r["protein_id"] == "PROT001"]
    assert len(prot001) == 1
    row = prot001[0]
    assert row["orthogroup"] == "OG0000001"
    assert row["lineage_category"] == "broadly_shared"
    assert row["n_species_in_og"] == "5"
    assert row["effectorp_prediction"] == "Non-effector"
    assert row["effectorp_cytoplasmic"] == "0.0"
    assert row["effectorp_apoplastic"] == "0.0"
    assert row["is_scrp"] == "false"
    assert "PF00188" in row["interproscan_domains"]
    assert row["protein_length"] == "54"
    assert row["cysteine_count"] == "2"
    assert row["priority_score"] == "1.000"


@pytest.mark.workflow("Test CollectEvidences with mock data")
def test_pathogen_specific_protein(workflow_dir):
    """PROT002 is in OG with target + 2 pathogenic only -> pathogen_specific."""
    _, rows = _read_evidence_table(workflow_dir)
    prot002 = [r for r in rows if r["protein_id"] == "PROT002"]
    assert len(prot002) == 1
    row = prot002[0]
    assert row["orthogroup"] == "OG0000002"
    assert row["lineage_category"] == "pathogen_specific"
    assert row["n_species_in_og"] == "3"
    assert row["effectorp_prediction"] == "Cytoplasmic/apoplastic effector"
    assert row["effectorp_cytoplasmic"] == "0.892"
    assert row["effectorp_apoplastic"] == "0.756"
    assert row["is_scrp"] == "true"
    assert "SSF57095" in row["interproscan_domains"]
    assert row["protein_length"] == "51"
    assert row["cysteine_count"] == "8"
    assert row["priority_score"] == "4.892"


@pytest.mark.workflow("Test CollectEvidences with mock data")
def test_species_specific_protein(workflow_dir):
    """PROT003 is in OG with only target -> species_specific."""
    _, rows = _read_evidence_table(workflow_dir)
    prot003 = [r for r in rows if r["protein_id"] == "PROT003"]
    assert len(prot003) == 1
    row = prot003[0]
    assert row["orthogroup"] == "OG0000003"
    assert row["lineage_category"] == "species_specific"
    assert row["n_species_in_og"] == "1"
    assert row["effectorp_prediction"] == "Apoplastic effector"
    assert row["effectorp_cytoplasmic"] == "0.0"
    assert row["effectorp_apoplastic"] == "0.83"
    assert row["is_scrp"] == "false"
    assert row["protein_length"] == "51"
    assert row["cysteine_count"] == "7"
    assert row["priority_score"] == "5.830"


@pytest.mark.workflow("Test CollectEvidences with mock data")
def test_unassigned_protein(workflow_dir):
    """PROT004 is unassigned (not in any orthogroup)."""
    _, rows = _read_evidence_table(workflow_dir)
    prot004 = [r for r in rows if r["protein_id"] == "PROT004"]
    assert len(prot004) == 1
    row = prot004[0]
    assert row["orthogroup"] == "unassigned"
    assert row["lineage_category"] == "unassigned"
    assert row["n_species_in_og"] == "0"
    assert row["effectorp_prediction"] == "Non-effector"
    assert row["effectorp_cytoplasmic"] == "0.0"
    assert row["effectorp_apoplastic"] == "0.0"
    assert row["is_scrp"] == "false"
    assert row["interproscan_domains"] == ""
    assert row["protein_length"] == "51"
    assert row["cysteine_count"] == "2"
    assert row["priority_score"] == "3.000"


@pytest.mark.workflow("Test CollectEvidences with mock data")
def test_priority_score_ordering(workflow_dir):
    """Priority scores must follow: species_specific > pathogen_specific > unassigned > broadly_shared."""
    _, rows = _read_evidence_table(workflow_dir)
    scores = {r["protein_id"]: float(r["priority_score"]) for r in rows}
    # PROT003 (species_specific) > PROT002 (pathogen_specific) > PROT004 (unassigned) > PROT001 (broadly_shared)
    assert scores["PROT003"] > scores["PROT002"]
    assert scores["PROT002"] > scores["PROT004"]
    assert scores["PROT004"] > scores["PROT001"]


@pytest.mark.workflow("Test CollectEvidences with mock data")
def test_priority_score_range(workflow_dir):
    """All priority scores must be in [0.0, 7.0]."""
    _, rows = _read_evidence_table(workflow_dir)
    for row in rows:
        score = float(row["priority_score"])
        assert 0.0 <= score <= 7.0, f"{row['protein_id']} score {score} out of range"
