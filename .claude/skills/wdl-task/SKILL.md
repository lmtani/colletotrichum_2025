---
name: wdl-task
description: Creates a complete WDL task with pytest-workflow tests. Writes the task WDL file, creates pytest-workflow YAML test configuration, runs the test with miniwdl and pytest --kwd, and debugs failures by inspecting outputs.
argument-hint: [task-name] [tool-description]
disable-model-invocation: true
allowed-tools: Write, Edit, Read, Bash, Glob, Grep
---

# WDL Task Creator with pytest-workflow Testing

Create a complete WDL task with full testing pipeline using pytest-workflow and miniwdl.

## Process Overview

You will follow this exact sequence:

1. **Create WDL Task** - Write the task in `wdl/tasks/{task_name}.wdl`
2. **Create Test Directory** - Set up `tests/tasks/{task_name}/`
3. **Create Test Files** - Write `inputs.json`, `test_{task_name}.yaml`, and optional `test_*.py`
4. **Install Dependencies** - Add pytest-workflow to project if needed
5. **Run Tests** - Execute `pytest tests/tasks/{task_name}/ --kwd -v`
6. **Debug Failures** - If tests fail, inspect the miniwdl output directory and fix issues
7. **Iterate** - Repeat steps 5-6 until tests pass

## WDL Task Template

Follow this structure for `wdl/tasks/{task_name}.wdl`:

```wdl
version 1.0

task {TaskName} {
  input {
    File input_file
    String output_prefix = "output"
    Int threads = 4
    String extra_args = ""
  }

  command <<<
    set -euo pipefail

    # Your tool command here
    {tool_name} \
      --input ~{input_file} \
      --output ~{output_prefix} \
      --threads ~{threads} \
      ~{extra_args}
  >>>

  output {
    File output_file = "~{output_prefix}.ext"
    # Add more outputs as needed
  }

  runtime {
    docker: "appropriate/container:version"
    cpu: threads
    memory: "16 GB"
  }
}
```

## Test Directory Structure

Create this structure in `tests/tasks/{task_name}/`:

```
tests/tasks/{task_name}/
├── inputs.json              # miniwdl input parameters
├── test_{task_name}.yaml    # pytest-workflow configuration
└── test_*.py                # Optional: custom Python tests
```

## pytest-workflow YAML Template

File: `tests/tasks/{task_name}/test_{task_name}.yaml`

```yaml
- name: "Test {TaskName} with sample data"
  tags:
    - {task_name}
    - integration
  command: >
    miniwdl run
    --task {TaskName}
    -i tests/tasks/{task_name}/inputs.json
    -d test-output/.
    wdl/tasks/{task_name}.wdl
  files:
    - path: "test-output/out/output_file/{expected_output_filename}"
      should_exist: true
      contains:
        - "expected_content"
      must_not_contain:
        - "ERROR"
        - "Exception"
  stdout:
    must_not_contain:
      - "ERROR"
      - "FATAL"
  stderr:
    must_not_contain:
      - "Exception"
      - "Error"
```

## Input JSON Template

File: `tests/tasks/{task_name}/inputs.json`

```json
{
  "{TaskName}.input_file": "tests/data/sample_input.ext",
  "{TaskName}.output_prefix": "test_output",
  "{TaskName}.threads": 2
}
```

## Python Test Template (Optional)

File: `tests/tasks/{task_name}/test_custom_validation.py`

```python
import json
import pathlib
import pytest


@pytest.mark.workflow("Test {TaskName} with sample data")
def test_output_validation(workflow_dir):
    """Custom validation of {TaskName} outputs."""

    # Check outputs.json exists and has expected keys
    outputs_file = pathlib.Path(workflow_dir, "test-output", "outputs.json")
    assert outputs_file.exists(), "outputs.json not found"

    outputs = json.loads(outputs_file.read_text())
    assert "{TaskName}.output_file" in outputs

    # Custom validation logic here
    output_file = pathlib.Path(workflow_dir, outputs["{TaskName}.output_file"])
    assert output_file.exists()
    assert output_file.stat().st_size > 0
```

## Dependencies Setup

Add to `pyproject.toml` if not present:

```toml
[tool.pytest.ini_options]
addopts = ["--git-aware"]  # Only copy git-tracked files to test directory

[project]
dependencies = [
    # existing dependencies
    "pytest-workflow>=2.0.0",
]
```

## Test Execution

Run tests with:

```bash
# Install dependencies first
uv sync

# Run the specific task test
pytest tests/tasks/{task_name}/ --kwd -v

# Or run all tests with a tag
pytest --tag {task_name} --kwd -v
```

## Debugging Failed Tests

When tests fail with `--kwd` flag:

1. **Find the test output directory** - Look for temp directory path in pytest output
2. **Check miniwdl logs**:
   ```bash
   cat test-output/task.log
   cat test-output/stdout.txt
   cat test-output/stderr.txt
   ```
3. **Check outputs**:
   ```bash
   cat test-output/outputs.json    # On success
   cat test-output/error.json      # On failure
   ls -la test-output/out/         # Output files
   ls -la test-output/work/        # Working directory
   ```
4. **Inspect actual vs expected**:
   - Compare file contents in `test-output/out/`
   - Check if output paths match the YAML test configuration
   - Verify file contents match `contains`/`must_not_contain` assertions

## Common Issues & Fixes

1. **Output path mismatch**: Check the actual structure in `test-output/out/` vs YAML `path:` field
2. **Container not found**: Verify the `docker:` field in runtime block
3. **Input file not found**: Ensure test data exists and paths in `inputs.json` are correct
4. **Tool command fails**: Check `task.log` for the actual command execution errors

## Instructions

When asked to create a WDL task:

1. Ask for clarification if needed: tool name, input/output formats, container image
2. Create the WDL task file following the template
3. Create the complete test structure
4. Run the tests with `pytest --kwd -v`
5. If tests fail, debug using the methods above and fix the task
6. Iterate until tests pass
7. Report success with test execution summary

Always use the `--kwd` flag so that test directories are preserved for debugging.