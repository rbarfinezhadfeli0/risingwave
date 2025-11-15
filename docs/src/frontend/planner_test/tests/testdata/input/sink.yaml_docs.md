# Documentation: sink.yaml

## File Metadata
- **Path:** `src/frontend/planner_test/tests/testdata/input/sink.yaml`
- **Type:** .yaml
- **Size:** 6023 characters, 161 lines
- **Language:** YAML

## Original Source

```yaml
- id: create_upsert_jdbc_sink_with_downstream_pk1
  sql: |
    create table t1 (v1 int, v2 double precision, v3 varchar, v4 bigint, v5 decimal, primary key (v3,v4));
    explain create sink s1_mysql as select v1, v2, v3, v5 from t1 WITH (
      connector='jdbc',
      primary_key='v1,v2',
      jdbc.url='jdbc:mysql://127.0.0.1:8306/mydb?user=root',
      table.name='t1sink',
      type='upsert');
  expected_outputs:
    - explain_output
- id: create_upsert_jdbc_sink_with_downstream_pk2
  sql: |
    create table t1 (v1 int, v2 double precision, v3 varchar, v4 bigint, v5 decimal, primary key (v1,v2));
    explain create sink s1_mysql as select v1, v2, v3, v5 from t1 WITH (
      connector='jdbc',
      primary_key='v3, v5',
      jdbc.url='jdbc:mysql://127.0.0.1:8306/mydb?user=root',
      table.name='t1sink',
      type='upsert');
  expected_outputs:
    - explain_output
- id: create_upsert_jdbc_sink_with_downstream_pk1
  sql: |
    create table t1 (v1 int, v2 double precision, v3 varchar, v4 bigint, v5 decimal, primary key (v3,v4));
    explain (distsql, verbose) create sink s1_mysql as select v1, v2, v3, v5 from t1 WITH (
      connector='jdbc',
      primary_key='v1,v2',
      jdbc.url='jdbc:mysql://127.0.0.1:8306/mydb?user=root',
      table.name='t1sink',
      type='upsert');
  expected_outputs:
    - explain_output
- id: create_upsert_jdbc_sink_with_downstream_pk2
  sql: |
    create table t1 (v1 int, v2 double precision, v3 varchar, v4 bigint, v5 decimal, primary key (v1,v2));
    explain (distsql, verbose) create sink s1_mysql as select v1, v2, v3, v5 from t1 WITH (
      connector='jdbc',
      primary_key='v3, v5',
      jdbc.url='jdbc:mysql://127.0.0.1:8306/mydb?user=root',
      table.name='t1sink',
      type='upsert');
  expected_outputs:
    - explain_output
- id: create_appendonly_jdbc_sink
  sql: |
    create table t1 (v1 int, v2 double precision, v3 varchar, v4 bigint, v5 decimal, primary key (v1,v2));
    explain create sink s1_mysql as select v1, v2, v3, v5 from t1 WITH (
      connector='jdbc',
      jdbc.url='jdbc:mysql://127.0.0.1:8306/mydb?user=root',
      table.name='t1sink',
      type='append-only',
      force_append_only='true');
  expected_outputs:
    - explain_output
- id: create_upsert_kafka_sink_with_downstream_pk1
  sql: |
    create table t1 (v1 int, v2 double precision, v3 varchar, v4 bigint, v5 decimal, primary key (v3,v4));
    explain create sink s1_mysql as select v1, v2, v3, v5 from t1 WITH (
      connector='kafka',
      topic='abc',
      type='upsert',
      primary_key='v1,v2'
    );
  expected_outputs:
    - explain_output
- id: downstream_pk_same_with_upstream
  sql: |
    create table t1 (v1 int, v2 double precision, v3 varchar, v4 bigint, v5 decimal, primary key (v3,v4));
    explain create sink s1_mysql as select v2, v1, count(*) from t1 group by v1, v2 WITH (
      connector='kafka',
      topic='abc',
      type='upsert',
      primary_key='v2,v1'
    );
  expected_outputs:
    - explain_output
- id: create_emit_on_close_sink
  sql: |
    create table t2 (a int, b int, watermark for b as b - 4) append only;
    explain create sink sk1 from t2 emit on window close with (connector='blackhole');
  expected_outputs:
    - explain_output
- id: create_mock_iceberg_sink_append_only_with_sparse_partition
  sql: |
    create table t1 (v1 int, v2 bigint, v3 varchar, v4 time);
    explain create sink s1 as select v1 as v1, v2 as v2, v3 as v3, v4 as v4 from t1 WITH (
      connector = 'iceberg',
      type = 'append-only',
      force_append_only = 'true',
      catalog.type = 'mock',
      catalog.name = 'demo',
      database.name = 'demo_db',
      table.name = 'sparse_table',
      warehouse.path = 's3://icebergdata/demo',
      s3.endpoint = 'http://127.0.0.1:9301',
      s3.region = 'us-east-1',
      s3.access.key = 'hummockadmin',
      s3.secret.key = 'hummockadmin'
    );
  expected_outputs:
    - explain_output
- id: create_mock_iceberg_sink_append_only_with_range_partition
  sql: |
    create table t1 (v1 date, v2 timestamp, v3 timestamp with time zone, v4 timestamp);
    explain create sink s1 as select v1 as v1, v2 as v2, v3 as v3, v4 as v4 from t1 WITH (
      connector = 'iceberg',
      type = 'append-only',
      force_append_only = 'true',
      catalog.type = 'mock',
      catalog.name = 'demo',
      database.name = 'demo_db',
      table.name = 'range_table',
      warehouse.path = 's3://icebergdata/demo',
      s3.endpoint = 'http://127.0.0.1:9301',
      s3.region = 'us-east-1',
      s3.access.key = 'hummockadmin',
      s3.secret.key = 'hummockadmin'
    );
  expected_outputs:
    - explain_output
- id: create_mock_iceberg_sink_upsert_with_sparse_partition
  sql: |
    create table t1 (v1 int, v2 bigint, v3 varchar, v4 time);
    explain create sink s1 as select v1 as v1, v2 as v2, v3 as v3, v4 as v4 from t1 WITH (
      connector = 'iceberg',
      type = 'upsert',
      catalog.type = 'mock',
      catalog.name = 'demo',
      database.name = 'demo_db',
      table.name = 'sparse_table',
      warehouse.path = 's3://icebergdata/demo',
      s3.endpoint = 'http://127.0.0.1:9301',
      s3.region = 'us-east-1',
      s3.access.key = 'hummockadmin',
      s3.secret.key = 'hummockadmin',
      primary_key = 'v1'
    );
  expected_outputs:
    - explain_output
- id: create_mock_iceberg_sink_upsert_with_range_partition
  sql: |
    create table t1 (v1 date, v2 timestamp, v3 timestamp with time zone, v4 timestamp);
    explain create sink s1 as select v1 as v1, v2 as v2, v3 as v3, v4 as v4 from t1 WITH (
      connector = 'iceberg',
      type = 'upsert',
      catalog.type = 'mock',
      catalog.name = 'demo',
      database.name = 'demo_db',
      table.name = 'range_table',
      warehouse.path = 's3://icebergdata/demo',
      s3.endpoint = 'http://127.0.0.1:9301',
      s3.region = 'us-east-1',
      s3.access.key = 'hummockadmin',
      s3.secret.key = 'hummockadmin',
      primary_key = 'v1'
    );
  expected_outputs:
    - explain_output


```

## High-Level Overview

This file (`sink.yaml`) is part of the RisingWave repository.

### YAML Configuration

This is a YAML configuration file. YAML is a human-friendly data serialization standard.

## Detailed Analysis

### File Statistics
- Total lines: 161
- Total characters: 6023
- Identifiers found: 19

### Extracted Identifiers

The following 19 identifiers were extracted from this file:

- `WITH`
- `count`
- `create_appendonly_jdbc_sink`
- `create_emit_on_close_sink`
- `create_mock_iceberg_sink_append_only_with_range_partition`
- `create_mock_iceberg_sink_append_only_with_sparse_partition`
- `create_mock_iceberg_sink_upsert_with_range_partition`
- `create_mock_iceberg_sink_upsert_with_sparse_partition`
- `demo_db`
- `downstream_pk_same_with_upstream`
- `expected_outputs`
- `explain`
- `explain_output`
- `force_append_only`
- `key`
- `primary_key`
- `range_table`
- `sparse_table`
- `with`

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
