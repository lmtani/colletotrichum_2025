import json
import pathlib
import tarfile

import pytest


@pytest.mark.workflow("Test ValidateProteomes with valid species")
def test_outputs_json_has_all_keys(workflow_dir):
    """All declared WDL outputs must appear in outputs.json."""
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())
    assert "ValidateProteomes.validated_tar_gz" in outputs


@pytest.mark.workflow("Test ValidateProteomes with valid species")
def test_output_is_valid_tar_gz(workflow_dir):
    """Output tar.gz must be a valid gzip tarball with the same species."""
    tar_path = pathlib.Path(
        workflow_dir,
        "test-output",
        "out",
        "validated_tar_gz",
        "validated_proteomes.tar.gz",
    )
    assert tar_path.exists()

    with tarfile.open(tar_path, "r:gz") as tf:
        names = {
            pathlib.Path(m.name).stem for m in tf.getmembers() if m.isfile()
        }

    assert "Colletotrichum_truncatum_2024" in names
    assert "Colletotrichum_musicola" in names
    assert "Colletotrichum_plurivorum" in names


@pytest.mark.workflow("Test ValidateProteomes fails with missing species")
def test_fail_stderr_lists_available_species(workflow_dir):
    """Stderr must list available species when validation fails."""
    stderr_file = pathlib.Path(workflow_dir, "test-output", "stderr.txt")
    assert stderr_file.exists()
    stderr = stderr_file.read_text()
    assert "Available species:" in stderr
