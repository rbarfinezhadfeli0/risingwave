# Documentation: run_demos.py

## File Metadata
- **Path:** `integration_tests/scripts/run_demos.py`
- **Type:** .py
- **Size:** 3322 characters, 101 lines
- **Language:** PY

## Original Source

```py
#!/usr/bin/python3

from os.path import (dirname, abspath)
import os
import sys
import subprocess
from time import sleep
import argparse


def run_sql_file(f: str, dir: str):
    print("Running SQL file: {} on RisingWave".format(f))
    # ON_ERROR_STOP=1 will let psql return error code when the query fails.
    # https://stackoverflow.com/questions/37072245/check-return-status-of-psql-command-in-unix-shell-scripting
    proc = subprocess.run(["psql", "-h", "localhost", "-p", "4566",
                           "-d", "dev", "-U", "root", "-f", f, "-v", "ON_ERROR_STOP=1", "-P", "pager=off"], check=True,
                          cwd=dir)
    if proc.returncode != 0:
        sys.exit(1)


def run_demo(demo: str, format: str, wait_time=40):
    file_dir = dirname(abspath(__file__))
    project_dir = dirname(file_dir)
    demo_dir = os.path.join(project_dir, demo)
    print("Running demo: {}".format(demo))

    subprocess.run(["docker", "compose", "up", "-d", "--build"], cwd=demo_dir, check=True)
    sleep(wait_time)

    prepare_file = 'prepare.sh'
    if os.path.exists(os.path.join(demo_dir, prepare_file)):
        subprocess.run(["bash", prepare_file], cwd=demo_dir, check=True)

    sql_files = ['create_source.sql', 'create_mv.sql', 'create_sink.sql', 'query.sql']
    for fname in sql_files:
        if format == 'protobuf':
            sql_file = os.path.join(demo_dir, "pb", fname)
            if os.path.isfile(sql_file):
                # Try to run the protobuf version first.
                run_sql_file(sql_file, demo_dir)
                sleep(10)
                continue
            # Fallback to default version when the protobuf version doesn't exist.
        sql_file = os.path.join(demo_dir, fname)
        if not os.path.exists(sql_file):
            continue
        run_sql_file(sql_file, demo_dir)
        sleep(10)


def iceberg_cdc_demo():
    demo = "iceberg-cdc"
    file_dir = dirname(abspath(__file__))
    project_dir = dirname(file_dir)
    demo_dir = os.path.join(project_dir, demo)
    print("Running demo: iceberg-cdc")
    subprocess.run(["bash", "./run_test.sh"], cwd=demo_dir, check=True)


def iceberg_sink_demo():
    demo = "iceberg-sink2"
    file_dir = dirname(abspath(__file__))
    project_dir = dirname(file_dir)
    demo_dir = os.path.join(project_dir, demo)
    print("Running demo: iceberg-sink2")
    subprocess.run(["bash", "./run.sh"], cwd=demo_dir, check=True)

def iceberg_source_demo():
    demo = "iceberg-source"
    file_dir = dirname(abspath(__file__))
    project_dir = dirname(file_dir)
    demo_dir = os.path.join(project_dir, demo)
    print("Running demo: iceberg-source")
    subprocess.run(["bash", "./run.sh"], cwd=demo_dir, check=True)


arg_parser = argparse.ArgumentParser(description="Run the demo")
arg_parser.add_argument(
    "--format",
    metavar="format",
    type=str,
    help="the format of output data",
    default="json",
)

arg_parser.add_argument("--case", metavar="case", type=str, help="the test case")
args = arg_parser.parse_args()

# disable telemetry in env
os.environ['ENABLE_TELEMETRY'] = "false"

if args.case == "iceberg-cdc":
    iceberg_cdc_demo()
elif args.case == "iceberg-sink":
    iceberg_sink_demo()
elif args.case == "iceberg-source":
    iceberg_source_demo()
else:
    run_demo(args.case, args.format)

```

## High-Level Overview

This file (`run_demos.py`) is part of the RisingWave repository.

### Python Source File

This is a Python source file. Python is a high-level, interpreted programming language.

## Detailed Analysis

### File Statistics
- Total lines: 101
- Total characters: 3322
- Identifiers found: 32

### Extracted Identifiers

The following 32 identifiers were extracted from this file:

- `ArgumentParser`
- `RisingWave`
- `abspath`
- `add_argument`
- `arg_parser`
- `create_mv`
- `create_sink`
- `create_source`
- `demo_dir`
- `dirname`
- `exists`
- `exit`
- `file_dir`
- `format`
- `iceberg_cdc_demo`
- `iceberg_sink_demo`
- `iceberg_source_demo`
- `import`
- `isfile`
- `join`
- `parse_args`
- `prepare_file`
- `print`
- `project_dir`
- `run`
- `run_demo`
- `run_sql_file`
- `run_test`
- `sleep`
- `sql_file`
- `sql_files`
- `wait_time`

## Code Structure

### Functions/Methods (5 found)

- `run_sql_file()`
- `run_demo()`
- `iceberg_cdc_demo()`
- `iceberg_sink_demo()`
- `iceberg_source_demo()`

## Usage Notes

This file is part of the RisingWave distributed SQL database system. For specific usage:

1. Review the code comments within the source
2. Check related files in the same directory
3. Refer to the repository documentation

## Related Files

See the folder index for related files in the same directory.

## Testing

Refer to the repository's test suite for testing this component. Tests may be located in:
- `tests/` directory
- Inline tests (for Rust files: `#[cfg(test)]` modules)
- Separate test files following the language's conventions

---

*Generated by Repo Book Generator v1.0.0*
