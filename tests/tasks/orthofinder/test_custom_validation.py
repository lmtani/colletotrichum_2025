import json
import pathlib
import tarfile

import pytest


@pytest.mark.workflow("Test OrthofinderFromTarGz with tiny proteomes")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())

    expected_keys = [
        "OrthofinderFromTarGz.results_tar_gz",
        "OrthofinderFromTarGz.orthogroups_genecount",
        "OrthofinderFromTarGz.orthogroups_tsv",
        "OrthofinderFromTarGz.orthogroups_txt",
        "OrthofinderFromTarGz.orthogroups_singlecopy_orthologues",
        "OrthofinderFromTarGz.ortogroups_unassigned_genes",
    ]
    for key in expected_keys:
        assert key in outputs, f"Missing output key: {key}"


@pytest.mark.workflow("Test OrthofinderFromTarGz with tiny proteomes")
def test_results_tarball_contains_orthogroups(workflow_dir):
    """The results tarball must contain the Orthogroups directory."""
    tarball = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "results_tar_gz",
        "orthofinder_results.tar.gz",
    )
    assert tarball.exists(), "results tarball not found"
    assert tarball.stat().st_size > 0, "results tarball is empty"

    with tarfile.open(tarball, "r:gz") as tf:
        names = tf.getnames()

    assert any("Orthogroups" in n for n in names), (
        "Orthogroups directory not found inside tarball"
    )
    assert any("Orthogroups.GeneCount.tsv" in n for n in names), (
        "GeneCount.tsv not found inside tarball"
    )


@pytest.mark.workflow("Test OrthofinderFromTarGz with tiny proteomes")
def test_genecount_has_all_species(workflow_dir):
    """GeneCount TSV header must list all 12 species from tiny_proteomes."""
    genecount = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "orthogroups_genecount",
        "Orthogroups.GeneCount.tsv",
    )
    assert genecount.exists()

    header = genecount.read_text().splitlines()[0]
    expected_species = [
        "Colletotrichum_fioriniae",
        "Colletotrichum_gloeosporioides",
        "Colletotrichum_graminicola",
        "Colletotrichum_higginsianum",
        "Colletotrichum_musicola",
        "Colletotrichum_nymphaeae",
        "Colletotrichum_orbiculare",
        "Colletotrichum_orchidophilum",
        "Colletotrichum_plurivorum",
        "Colletotrichum_sojae",
        "Colletotrichum_truncatum_2020",
        "Colletotrichum_truncatum_2024",
    ]
    for species in expected_species:
        assert species in header, f"Species {species} not found in GeneCount header"


@pytest.mark.workflow("Test OrthofinderFromTarGz with tiny proteomes")
def test_orthogroups_tsv_not_empty(workflow_dir):
    """Orthogroups.tsv must have at least one orthogroup row."""
    tsv = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "orthogroups_tsv",
        "Orthogroups.tsv",
    )
    assert tsv.exists()

    lines = tsv.read_text().strip().splitlines()
    assert len(lines) >= 2, (
        f"Orthogroups.tsv should have header + data rows, got {len(lines)} lines"
    )
