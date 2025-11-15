# Documentation: main.py

## File Metadata
- **Path:** `integration_tests/iceberg-source/python/main.py`
- **Type:** .py
- **Size:** 3823 characters, 122 lines
- **Language:** PY

## Original Source

```py
import argparse
import subprocess
from pyspark.sql import SparkSession
import configparser
import psycopg2
import time


def read_config(filename):
    config = configparser.ConfigParser()
    config.read(filename)
    print({section: dict(config[section]) for section in config.sections()})
    return config


class DockerCompose(object):
    def __init__(self, case_name: str):
        self.case_name = case_name

    def case_dir(self):
        return f"../docker/{self.case_name}"

    def get_ip(self, container_name):
        return subprocess.check_output([
            "docker", "inspect", "-f", "{{range.NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
            container_name], cwd=self.case_dir()).decode("utf-8").rstrip()

    def __enter__(self):
        subprocess.run(["docker-compose", "up", "-d", "--wait"], cwd=self.case_dir(), check=False)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        subprocess.run(["docker", "compose", "down", "-v", "--remove-orphans"], cwd=self.case_dir(),
                       capture_output=True,
                       check=True)


def init_spark_table(docker):
    spark_ip = docker.get_ip(f"{docker.case_name}-spark-1")
    url = f"sc://{spark_ip}:15002"
    print(f"Spark url is {url}")
    spark = SparkSession.builder.remote(url).getOrCreate()

    init_table_sqls = [
        "CREATE SCHEMA IF NOT EXISTS s1",
        "DROP TABLE IF EXISTS s1.t1",
        """
        CREATE TABLE s1.t1
        (
          id bigint,
          name string,
          distance bigint
        ) USING iceberg
        TBLPROPERTIES ('format-version'='2');
        """,
        """INSERT INTO s1.t1 VALUES (1, 'test', 100);"""
    ]

    for sql in init_table_sqls:
        print(f"Executing sql: {sql}")
        spark.sql(sql)


def init_risingwave_source(docker):
    config = read_config(f"{docker.case_dir()}/config.ini")

    source_config = config['source']
    source_param = ",\n".join([f"{k}='{v}'" for k, v in source_config.items()])

    sqls = [
        f"""
        CREATE SOURCE iceberg_source
        WITH (
            {source_param}
        );
        """
    ]

    rw_config = config['risingwave']
    with psycopg2.connect(database=rw_config['db'], user=rw_config['user'], host=rw_config['host'],
                          port=rw_config['port']) as conn:
        with conn.cursor() as cursor:
            for sql in sqls:
                print(f"Executing sql {sql}")
                cursor.execute(sql)

def check_risingwave_iceberg_source(docker):
    config = read_config(f"{docker.case_dir()}/config.ini")

    sqls = [
        "select count(*) from iceberg_source",
        "select count(*) from iceberg_source for system_time as of '2100-01-01 00:00:00+00:00'",
        "select count(*) from iceberg_source for system_time as of 4102444800"
    ]

    rw_config = config['risingwave']
    with psycopg2.connect(database=rw_config['db'], user=rw_config['user'], host=rw_config['host'],
                          port=rw_config['port']) as conn:
        with conn.cursor() as cursor:
            for sql in sqls:
                print(f"Executing sql {sql}")
                # execute sql and collect result
                cursor.execute(sql)
                result = cursor.fetchall()
                assert result[0][0] == 1, f"Inserted result is unexpected: {result[0][0]}, test failed"


def run_case(case):
    with DockerCompose(case) as docker:
        init_spark_table(docker)
        init_risingwave_source(docker)
        print("Let risingwave to run")
        time.sleep(5)
        check_risingwave_iceberg_source(docker)


if __name__ == "__main__":
    case_names = ["jdbc", "hive", "rest", "storage"]
    for case_name in case_names:
        print(f"Running test case: {case_name}")
        run_case(case_name)

```

## High-Level Overview

This file (`main.py`) is part of the RisingWave repository.

### Python Source File

This is a Python source file. Python is a high-level, interpreted programming language.

## Detailed Analysis

### File Statistics
- Total lines: 122
- Total characters: 3823
- Identifiers found: 47

### Extracted Identifiers

The following 47 identifiers were extracted from this file:

- `ConfigParser`
- `DockerCompose`
- `NetworkSettings`
- `SparkSession`
- `TBLPROPERTIES`
- `VALUES`
- `WITH`
- `capture_output`
- `case_dir`
- `case_name`
- `case_names`
- `check_output`
- `check_risingwave_iceberg_source`
- `connect`
- `container_name`
- `count`
- `cursor`
- `decode`
- `dict`
- `exc_tb`
- `exc_type`
- `exc_val`
- `execute`
- `fetchall`
- `getOrCreate`
- `get_ip`
- `iceberg_source`
- `init_risingwave_source`
- `init_spark_table`
- `init_table_sqls`
- `items`
- `join`
- `print`
- `read`
- `read_config`
- `remote`
- `rstrip`
- `run`
- `run_case`
- `rw_config`
- `sections`
- `sleep`
- `source_config`
- `source_param`
- `spark_ip`
- `sql`
- `system_time`

## Code Structure

### Functions/Methods (10 found)

- `read_config()`
- `__init__()`
- `case_dir()`
- `get_ip()`
- `__enter__()`
- `__exit__()`
- `init_spark_table()`
- `init_risingwave_source()`
- `check_risingwave_iceberg_source()`
- `run_case()`

### Types/Classes (1 found)

- `DockerCompose`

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
