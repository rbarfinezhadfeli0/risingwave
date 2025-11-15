# Documentation: ddl.slt

## File Metadata
- **Path:** `e2e_test/source_legacy/basic/old_row_format_syntax/ddl.slt`
- **Type:** .slt
- **Size:** 4130 characters, 199 lines
- **Language:** SLT

## Original Source

```slt
statement error topic invalid_topic not found
create source s (
  column1 varchar
) with (
  connector = 'kafka',
  topic = 'invalid_topic',
  properties.bootstrap.server = 'message_queue:29092'
) ROW FORMAT JSON;

statement error properties `scan_startup_mode` only supports earliest and latest or leaving it empty
create source invalid_startup_mode (
  column1 varchar
) with (
  connector = 'kafka',
  topic = 'kafka_1_partition_topic',
  scan.startup.mode = 'invalid',
  properties.bootstrap.server = 'message_queue:29092'
) ROW FORMAT JSON;

# TODO: Better to refine the error message.
statement error invalid digit found in string
create source invalid_startup_timestamp (
  column1 varchar
) with (
  connector = 'kafka',
  topic = 'kafka_1_partition_topic',
  scan.startup.timestamp_millis	= 'abc',
  properties.bootstrap.server = 'message_queue:29092'
) ROW FORMAT JSON;

statement error Schema definition is required, either from SQL or schema registry.
create source invalid_schema_definition
with (
  connector = 'kafka',
  topic = 'kafka_1_partition_topic',
  upsert = 'true',
  properties.bootstrap.server = 'message_queue:29092'
) FORMAT PLAIN ENCODE JSON;

statement ok
create source upsert_source (
  column1 varchar
) with (
  connector = 'kafka',
  topic = 'kafka_1_partition_topic',
  upsert = 'true',
  properties.bootstrap.server = 'message_queue:29092'
) ROW FORMAT JSON;

statement ok
drop source upsert_source;

# Will fail at the parser phase.
statement error
create source invalid_format with (
  connector = 'kafka',
  topic = 'kafka_1_partition_topic',
  properties.bootstrap.server = 'message_queue:29092'
) row format abc;

statement ok
create table s (
  column1 varchar
) with (
  connector = 'kafka',
  topic = 'kafka_1_partition_topic',
  properties.bootstrap.server = 'message_queue:29092'
) ROW FORMAT JSON;

statement ok
drop table s

query T
show sources
----

query T
show tables
----

statement ok
create source s (
  column1 varchar
) with (
  connector = 'kafka',
  topic = 'kafka_1_partition_topic',
  properties.bootstrap.server = 'message_queue:29092'
) ROW FORMAT JSON;

statement ok
create materialized view mv_1 as select * from s

statement error Permission denied
drop source s

statement ok
drop materialized view mv_1

statement ok
drop source s

query T
show sources
----

query T
show tables
----

statement ok
create source s (
  column1 varchar
) with (
  connector = 'kafka',
  topic = 'kafka_1_partition_topic',
  properties.bootstrap.server = 'message_queue:29092'
) ROW FORMAT JSON;

query T
show sources
----
s

query T
show tables
----

statement ok
drop source s

statement ok
create table s (
  column1 varchar
) with (
  connector = 'kafka',
  topic = 'kafka_1_partition_topic',
  properties.bootstrap.server = 'message_queue:29092'
) ROW FORMAT JSON;

# We should introduce `show connectors` to display all connectors created via both
# `create source` and `create table`.
query T
show sources
----
s

query T
show tables
----
s

statement ok
drop table s

# `DEBEZIUM_MONGO_JSON` requires the source table have `_id` and `payload` columns.
statement error
create source s (
  a int,
  b int
) with (
  connector = 'kafka',
  topic = 'kafka_1_partition_topic',
  properties.bootstrap.server = 'message_queue:29092',
) ROW FORMAT DEBEZIUM_MONGO_JSON;

# `DEBEZIUM_MONGO_JSON` requires the `_id` column is primary key.
statement error
create source s (
  _id jsonb,
  payload jsonb
) with (
  connector = 'kafka',
  topic = 'kafka_1_partition_topic',
  properties.bootstrap.server = 'message_queue:29092',
) ROW FORMAT DEBEZIUM_MONGO_JSON;

# `DEBEZIUM_MONGO_JSON` requires the `payload` column is jsonb type.
statement error
create source s (
  _id varchar primary key,
  payload int
) with (
  connector = 'kafka',
  topic = 'kafka_1_partition_topic',
  properties.bootstrap.server = 'message_queue:29092',
) ROW FORMAT DEBEZIUM_MONGO_JSON;

statement ok
create source s (
  column1 varchar
) with (
  connector = 'kafka',
  topic = 'kafka_1_partition_topic',
  properties.bootstrap.server = 'message_queue:29092',
) ROW FORMAT JSON;

statement ok
drop source s;

```

## High-Level Overview

This file (`ddl.slt`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 199
- Total characters: 4130
- Identifiers found: 10

### Extracted Identifiers

The following 10 identifiers were extracted from this file:

- `invalid_format`
- `invalid_schema_definition`
- `invalid_startup_mode`
- `invalid_startup_timestamp`
- `invalid_topic`
- `message_queue`
- `scan_startup_mode`
- `timestamp_millis`
- `upsert_source`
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
