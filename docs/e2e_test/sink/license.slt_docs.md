# Documentation: license.slt

## File Metadata
- **Path:** `e2e_test/sink/license.slt`
- **Type:** .slt
- **Size:** 4869 characters, 211 lines
- **Language:** SLT

## Original Source

```slt
statement ok
SET RW_IMPLICIT_FLUSH TO true;

statement ok
ALTER SYSTEM SET license_key TO '';

statement ok
CREATE TABLE t (k INT);

statement error
CREATE SINK dynamodb_sink
FROM
  t
WITH
(
  connector = 'dynamodb',
  table = 'xx',
  primary_key = 'k',
  region = 'xx',
  access_key = 'xx',
  secret_key = 'xx'
);
----
db error: ERROR: Failed to run the query

Caused by these errors (recent errors listed first):
  1: gRPC request to meta service (call `/ddl_service.DdlService/CreateSink`) failed: Internal error
  2: failed to validate sink
  3: Internal error
  4: feature DynamoDbSink is only available for tier Paid and above, while the current tier is Free

Hint: You may want to set a license key with `ALTER SYSTEM SET license_key = '...';` command.


statement error
CREATE SINK snowflake_sink
FROM t
WITH (
    connector = 'snowflake',
    type = 'append-only',
    force_append_only = 'true',
    s3.bucket_name = 'xx',
    s3.credentials.access = 'xx',
    s3.credentials.secret = 'xx',
    s3.region_name = 'xx',
    s3.path = 'xx',
);
----
db error: ERROR: Failed to run the query

Caused by these errors (recent errors listed first):
  1: gRPC request to meta service (call `/ddl_service.DdlService/CreateSink`) failed: Internal error
  2: failed to validate sink
  3: Internal error
  4: feature SnowflakeSink is only available for tier Paid and above, while the current tier is Free

Hint: You may want to set a license key with `ALTER SYSTEM SET license_key = '...';` command.


statement error
CREATE SINK opensearch_sink
FROM t
WITH (
    connector = 'opensearch',
    url = 'xx',
    username = 'xx',
    password = 'xx',
);
----
db error: ERROR: Failed to run the query

Caused by these errors (recent errors listed first):
  1: gRPC request to meta service (call `/ddl_service.DdlService/CreateSink`) failed: Internal error
  2: failed to validate sink
  3: feature OpenSearchSink is only available for tier Paid and above, while the current tier is Free

Hint: You may want to set a license key with `ALTER SYSTEM SET license_key = '...';` command.


statement error
CREATE SINK bigquery_sink
FROM
  t
WITH
(
  connector = 'bigquery',
  type = 'append-only',
  force_append_only='true',
  bigquery.local.path= 'xx',
  bigquery.project= 'xx',
  bigquery.dataset= 'xx',
  bigquery.table= 'xx'
);
----
db error: ERROR: Failed to run the query

Caused by these errors (recent errors listed first):
  1: gRPC request to meta service (call `/ddl_service.DdlService/CreateSink`) failed: Internal error
  2: failed to validate sink
  3: Internal error
  4: feature BigQuerySink is only available for tier Paid and above, while the current tier is Free

Hint: You may want to set a license key with `ALTER SYSTEM SET license_key = '...';` command.


statement ok
ALTER SYSTEM SET license_key TO DEFAULT;

statement ok
flush;

statement ok
CREATE SINK file_sink
FROM
  t
WITH
(
  connector = 's3',
  s3.region_name = 'us-east-1',
  s3.bucket_name = 'test',
  s3.path = '',
  type = 'append-only',
  force_append_only='true'
) FORMAT PLAIN ENCODE PARQUET(force_append_only='true');


statement error
CREATE SINK dynamodb_sink
FROM
  t
WITH
(
  connector = 'dynamodb',
  table = 'xx',
  primary_key = 'xx',
  region = 'xx',
  access_key = 'xx',
  secret_key = 'xx'
);
----
db error: ERROR: Failed to run the query

Caused by these errors (recent errors listed first):
  1: Sink error
  2: Sink primary key column not found: xx. Please use ',' as the delimiter for different primary key columns.


statement ok
CREATE SINK snowflake_sink
FROM t
WITH (
    connector = 'snowflake',
    type = 'append-only',
    force_append_only = 'true',
    s3.bucket_name = 'xx',
    s3.credentials.access = 'xx',
    s3.credentials.secret = 'xx',
    s3.region_name = 'xx',
    s3.path = 'xx',
);


statement error
CREATE SINK opensearch_sink
FROM t
WITH (
    connector = 'opensearch',
    url = 'xx',
    username = 'xx',
    password = 'xx',
    index = 'xx',
);
----
db error: ERROR: Failed to run the query

Caused by these errors (recent errors listed first):
  1: gRPC request to meta service (call `/ddl_service.DdlService/CreateSink`) failed: Internal error
  2: failed to validate sink
  3: sink cannot pass validation: INTERNAL: Connection is closed


statement error
CREATE SINK bigquery_sink
FROM
  t
WITH
(
  connector = 'bigquery',
  type = 'append-only',
  force_append_only='true',
  bigquery.local.path= 'xx',
  bigquery.project= 'xx',
  bigquery.dataset= 'xx',
  bigquery.table= 'xx'
);
----
db error: ERROR: Failed to run the query

Caused by these errors (recent errors listed first):
  1: gRPC request to meta service (call `/ddl_service.DdlService/CreateSink`) failed: Internal error
  2: failed to validate sink
  3: BigQuery error
  4: No such file or directory (os error 2)


statement ok
DROP SINK snowflake_sink;

statement ok
DROP TABLE t;

```

## High-Level Overview

This file (`license.slt`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 211
- Total characters: 4869
- Identifiers found: 25

### Extracted Identifiers

The following 25 identifiers were extracted from this file:

- `BigQuery`
- `BigQuerySink`
- `CreateSink`
- `DdlService`
- `DynamoDbSink`
- `OpenSearchSink`
- `PARQUET`
- `SnowflakeSink`
- `WITH`
- `access_key`
- `bigquery_sink`
- `bucket_name`
- `ddl_service`
- `directory`
- `dynamodb_sink`
- `errors`
- `file_sink`
- `force_append_only`
- `license_key`
- `opensearch_sink`
- `primary_key`
- `region_name`
- `secret_key`
- `service`
- `snowflake_sink`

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
