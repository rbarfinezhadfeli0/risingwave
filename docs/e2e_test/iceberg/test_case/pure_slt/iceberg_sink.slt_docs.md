# Documentation: iceberg_sink.slt

## File Metadata
- **Path:** `e2e_test/iceberg/test_case/pure_slt/iceberg_sink.slt`
- **Type:** .slt
- **Size:** 3806 characters, 155 lines
- **Language:** SLT

## Original Source

```slt
system ok
sparksql --e "
DROP TABLE IF EXISTS demo.demo_db.e2e_demo_table PURGE;
DROP TABLE IF EXISTS demo.demo_db.e2e_auto_create_table PURGE;
CREATE TABLE demo.demo_db.e2e_demo_table(v1 int, v2 bigint, v3 string) TBLPROPERTIES ('format-version'='2');
"

statement ok
set sink_decouple = false;

statement ok
CREATE TABLE t6 (v1 int primary key, v2 bigint, v3 varchar);

statement ok
CREATE MATERIALIZED VIEW mv6 AS SELECT * FROM t6;

statement ok
CREATE SECRET iceberg_s3_access_key WITH (
  backend = 'meta'
) as 'hummockadmin_wrong';

statement ok
ALTER SECRET iceberg_s3_access_key WITH (
  backend = 'meta'
) as 'hummockadmin';

statement ok
CREATE SECRET iceberg_s3_secret_key WITH (
  backend = 'meta'
) as 'hummockadmin';

statement ok
CREATE SINK s6 AS select mv6.v1 as v1, mv6.v2 as v2, mv6.v3 as v3 from mv6 WITH (
    connector = 'iceberg',
    type = 'upsert',
    primary_key = 'v1',
    warehouse.path = 's3a://icebergdata',
    s3.endpoint = 'http://127.0.0.1:9301',
    s3.access.key = secret iceberg_s3_access_key,
    s3.secret.key = secret iceberg_s3_secret_key,
    s3.region = 'us-east-1',
    catalog.name = 'demo',
    catalog.type = 'storage',
    database.name='demo_db',
    table.name='e2e_demo_table',
);

statement ok
CREATE SOURCE iceberg_demo_source WITH (
    connector = 'iceberg',
    warehouse.path = 's3a://icebergdata',
    s3.endpoint = 'http://127.0.0.1:9301',
    s3.access.key = secret iceberg_s3_access_key,
    s3.secret.key = secret iceberg_s3_secret_key,
    s3.region = 'us-east-1',
    catalog.name = 'demo',
    catalog.type = 'storage',
    database.name='demo_db',
    table.name='e2e_demo_table'
);

statement ok
CREATE SINK s7 AS select mv6.v1 as v1, mv6.v2 as v2, mv6.v3 as v3 from mv6 WITH (
    connector = 'iceberg',
    type = 'upsert',
    primary_key = 'v1',
    warehouse.path = 's3a://icebergdata',
    s3.endpoint = 'http://127.0.0.1:9301',
    s3.access.key = secret iceberg_s3_access_key,
    s3.secret.key = secret iceberg_s3_secret_key,
    s3.region = 'us-east-1',
    catalog.name = 'demo',
    catalog.type = 'storage',
    database.name='demo_db',
    table.name='e2e_auto_create_table',
    commit_checkpoint_interval = 1,
    create_table_if_not_exists = 'true',
    partition_by = 'v1'
);

statement ok
CREATE SOURCE iceberg_e2e_auto_create_table WITH (
    connector = 'iceberg',
    warehouse.path = 's3a://icebergdata',
    s3.endpoint = 'http://127.0.0.1:9301',
    s3.access.key = secret iceberg_s3_access_key,
    s3.secret.key = secret iceberg_s3_secret_key,
    s3.region = 'us-east-1',
    catalog.name = 'demo',
    catalog.type = 'storage',
    database.name='demo_db',
    table.name='e2e_auto_create_table'
);

statement ok
INSERT INTO t6 VALUES (1, 2, '1-2'), (2, 2, '2-2'), (3, 2, '3-2'), (5, 2, '5-2'), (8, 2, '8-2'), (13, 2, '13-2'), (21, 2, '21-2');

statement ok
FLUSH;

sleep 5s

query I
select count(*) from rw_iceberg_snapshots where source_name = 'iceberg_demo_source';
----
1

query I
select count(*) from rw_iceberg_snapshots where source_name = 'iceberg_e2e_auto_create_table';
----
1

query I
select sum(record_count) from rw_iceberg_files where source_name = 'iceberg_demo_source';
----
7

query I
select sum(record_count) from rw_iceberg_files where source_name = 'iceberg_e2e_auto_create_table';
----
7

statement ok
INSERT INTO t6 VALUES (1, 50, '1-50');

statement ok
FLUSH;

sleep 5s

statement ok
DROP SOURCE iceberg_demo_source;

statement ok
DROP SOURCE iceberg_e2e_auto_create_table;

statement ok
DROP TABLE t6 cascade;

# check sink destination iceberg
system ok
sparksql --e "SELECT * FROM demo.demo_db.e2e_demo_table ORDER BY v1;" 2>/dev/null | tail -n +2
----
1	50	1-50
2	2	2-2
3	2	3-2
5	2	5-2
8	2	8-2
13	2	13-2
21	2	21-2


system ok
sparksql --e "drop table demo.demo_db.e2e_demo_table;"

```

## High-Level Overview

This file (`iceberg_sink.slt`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 155
- Total characters: 3806
- Identifiers found: 18

### Extracted Identifiers

The following 18 identifiers were extracted from this file:

- `TBLPROPERTIES`
- `VALUES`
- `WITH`
- `commit_checkpoint_interval`
- `count`
- `create_table_if_not_exists`
- `demo_db`
- `e2e_demo_table`
- `hummockadmin_wrong`
- `iceberg_demo_source`
- `partition_by`
- `primary_key`
- `record_count`
- `rw_iceberg_files`
- `rw_iceberg_snapshots`
- `sink_decouple`
- `source_name`
- `sum`

## Code Structure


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
