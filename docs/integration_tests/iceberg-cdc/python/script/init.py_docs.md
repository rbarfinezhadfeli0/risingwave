# Documentation: init.py

## File Metadata
- **Path:** `integration_tests/iceberg-cdc/python/script/init.py`
- **Type:** .py
- **Size:** 3344 characters, 107 lines
- **Language:** PY

## Original Source

```py
from pyspark.sql import SparkSession
import configparser
import psycopg2


def init_spark_table(args):
    spark_config = args['spark']
    spark = SparkSession.builder.remote(spark_config['url']).getOrCreate()

    init_table_sqls = [
        "CREATE SCHEMA IF NOT EXISTS s1",
        "DROP TABLE IF EXISTS s1.t1",
        """
        CREATE TABLE s1.t1
        (
            user_id string,
            target_id string,
            target_type string,
            event_timestamp string,
            behavior_type string,
            parent_target_type string,
            parent_target_id string
        ) USING iceberg
        TBLPROPERTIES ('format-version'='2');
        """,
    ]

    for sql in init_table_sqls:
        print(f"Executing sql: {sql}")
        spark.sql(sql)


def init_risingwave_mv(args):
    rw_config = args['risingwave']
    sqls = [
        "set streaming_parallelism = 4",
        """
        CREATE TABLE user_behaviors (
            user_id VARCHAR,
            target_id VARCHAR,
            target_type VARCHAR,
            event_timestamp VARCHAR,
            behavior_type VARCHAR,
            parent_target_type VARCHAR,
            parent_target_id VARCHAR,
            PRIMARY KEY(user_id, target_id, event_timestamp)
        ) with (
            connector = 'mysql-cdc',
            hostname = 'mysql',
            port = '3306',
            username = 'root',
            password = '123456',
            database.name = 'mydb',
            table.name = 'user_behaviors',
            server.id = '1'
        );
        """,
        # f"""
        # CREATE SINK s1
        # AS SELECT * FROM user_behaviors
        # WITH (
        #     connector='iceberg',
        #     type='upsert',
        #     primary_key = 'user_id, target_id, event_timestamp',
        #     catalog.type = 'storage',
        #     s3.endpoint = 'http://minio-0:9301',
        #     s3.access.key = 'hummockadmin',
        #     s3.secret.key = 'hummockadmin',
        #     database.name='demo',
        #     table.name='s1.t1',warehouse.path = 's3://hummock001/icebergdata/demo',s3.region = 'us-east-1'
        # );
        # """
        f"""
        CREATE SINK s1
        AS SELECT * FROM user_behaviors
        WITH (
            connector='iceberg',
            type='upsert',
            primary_key = 'user_id, target_id, event_timestamp',
            catalog.type = 'rest',
            catalog.uri = 'http://rest:8181',
            s3.endpoint = 'http://minio-0:9301',
            s3.access.key = 'hummockadmin',
            s3.secret.key = 'hummockadmin',
            catalog.name='demo',
            database.name='s1',
            table.name='t1',
            warehouse.path = 's3://icebergdata/demo',
            s3.region = 'us-east-1'
        );
        """
    ]
    with psycopg2.connect(database=rw_config['db'], user=rw_config['user'], host=rw_config['host'],
                          port=rw_config['port']) as conn:
        with conn.cursor() as cursor:
            for sql in sqls:
                print(f"Executing sql {sql}")
                cursor.execute(sql)


if __name__ == "__main__":
    config = configparser.ConfigParser()
    config.read("config.ini")
    print({section: dict(config[section]) for section in config.sections()})
    init_spark_table(config)
    init_risingwave_mv(config)

```

## High-Level Overview

This file (`init.py`) is part of the RisingWave repository.

### Python Source File

This is a Python source file. Python is a high-level, interpreted programming language.

## Detailed Analysis

### File Statistics
- Total lines: 107
- Total characters: 3344
- Identifiers found: 31

### Extracted Identifiers

The following 31 identifiers were extracted from this file:

- `ConfigParser`
- `KEY`
- `SparkSession`
- `TBLPROPERTIES`
- `WITH`
- `behavior_type`
- `connect`
- `cursor`
- `dict`
- `event_timestamp`
- `execute`
- `getOrCreate`
- `init_risingwave_mv`
- `init_spark_table`
- `init_table_sqls`
- `parent_target_id`
- `parent_target_type`
- `primary_key`
- `print`
- `read`
- `remote`
- `rw_config`
- `sections`
- `spark_config`
- `sql`
- `streaming_parallelism`
- `target_id`
- `target_type`
- `user_behaviors`
- `user_id`
- `with`

## Code Structure

### Functions/Methods (2 found)

- `init_spark_table()`
- `init_risingwave_mv()`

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
