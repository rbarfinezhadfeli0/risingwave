# Documentation: alter_source_shared.slt

## File Metadata
- **Path:** `e2e_test/source_inline/kafka/protobuf/alter_source_shared.slt`
- **Type:** .slt
- **Size:** 3519 characters, 115 lines
- **Language:** SLT

## Original Source

```slt
control substitution on

system ok
rpk topic delete pb_alter_source_shared_test || true; \
(rpk sr subject delete 'pb_alter_source_shared_test-value' && rpk sr subject delete 'pb_alter_source_shared_test-value' --permanent) || true;

system ok
python3 e2e_test/source_inline/kafka/protobuf/pb.py "${RISEDEV_KAFKA_BOOTSTRAP_SERVERS}" "${RISEDEV_SCHEMA_REGISTRY_URL}" "pb_alter_source_shared_test" 20 user

statement ok
CREATE SOURCE src_user
INCLUDE timestamp -- include explicitly here to test a bug found in https://github.com/risingwavelabs/risingwave/pull/17293
WITH (
    ${RISEDEV_KAFKA_WITH_OPTIONS_COMMON},
    topic = 'pb_alter_source_shared_test',
    scan.startup.mode = 'earliest'
)
FORMAT PLAIN ENCODE PROTOBUF(
    schema.registry = '${RISEDEV_SCHEMA_REGISTRY_URL}',
    message = 'test.User'
);

query T
SELECT SUBSTRING(definition, 1, POSITION(' WITH' IN definition) - 1) FROM rw_sources WHERE name = 'src_user';
----
CREATE SOURCE src_user (id INT, name CHARACTER VARYING, address CHARACTER VARYING, city CHARACTER VARYING, gender CHARACTER VARYING, sc STRUCT<file_name CHARACTER VARYING>) INCLUDE timestamp

statement ok
CREATE MATERIALIZED VIEW mv_user AS SELECT * FROM src_user;

statement ok
CREATE MATERIALIZED VIEW mv_user_2 AS SELECT * FROM src_user;

# age is new field
statement error
SELECT age FROM mv_user;

# Push more events with extended fields
system ok
python3 e2e_test/source_inline/kafka/protobuf/pb.py "${RISEDEV_KAFKA_BOOTSTRAP_SERVERS}" "${RISEDEV_SCHEMA_REGISTRY_URL}" "pb_alter_source_shared_test" 5 user_with_more_fields

sleep 5s


# set session variable shouldn't affect existing source.
statement ok
set streaming_use_shared_source to false;

# Refresh source schema
statement ok
ALTER SOURCE src_user REFRESH SCHEMA;

query T
SELECT SUBSTRING(definition, 1, POSITION(' WITH' IN definition) - 1) FROM rw_sources WHERE name = 'src_user';
----
CREATE SOURCE src_user (id INT, name CHARACTER VARYING, address CHARACTER VARYING, city CHARACTER VARYING, gender CHARACTER VARYING, sc STRUCT<file_name CHARACTER VARYING>, age INT) INCLUDE timestamp

# Check it should still be shared source <https://github.com/risingwavelabs/risingwave/issues/19799>
query
EXPLAIN CREATE MATERIALIZED VIEW mv_user_more AS SELECT * FROM src_user;
----
StreamMaterialize { columns: [id, name, address, city, gender, sc, _rw_kafka_timestamp, age, _row_id(hidden)], stream_key: [_row_id], pk_columns: [_row_id], pk_conflict: NoCheck }
└─StreamProject { exprs: [id, name, address, city, gender, sc, _rw_kafka_timestamp, age, _row_id] }
  └─StreamRowIdGen { row_id_index: 9 }
    └─StreamSourceScan { columns: [id, name, address, city, gender, sc, _rw_kafka_timestamp, _rw_kafka_partition, _rw_kafka_offset, _row_id, age] }


statement ok
CREATE MATERIALIZED VIEW mv_user_more AS SELECT * FROM src_user;

statement ok
flush;


query ????
SELECT COUNT(*) FROM mv_user;
----
25

query ????
SELECT COUNT(*) FROM mv_user_2;
----
25

query ????
SELECT COUNT(*), MAX(age), MIN(age), SUM(age) FROM mv_user_more;
----
25	104	0	510

# Push more events with extended fields
system ok
python3 e2e_test/source_inline/kafka/protobuf/pb.py "${RISEDEV_KAFKA_BOOTSTRAP_SERVERS}" "${RISEDEV_SCHEMA_REGISTRY_URL}" "pb_alter_source_shared_test" 5 user_with_more_fields

sleep 5s


query ????
SELECT COUNT(*) FROM mv_user;
----
30

query ????
SELECT COUNT(*) FROM mv_user_2;
----
30

query ????
SELECT COUNT(*), MAX(age), MIN(age), SUM(age) FROM mv_user_more;
----
30	104	0	1020


statement ok
DROP SOURCE src_user CASCADE;

```

## High-Level Overview

This file (`alter_source_shared.slt`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 115
- Total characters: 3519
- Identifiers found: 26

### Extracted Identifiers

The following 26 identifiers were extracted from this file:

- `COUNT`
- `MAX`
- `MIN`
- `NoCheck`
- `POSITION`
- `PROTOBUF`
- `SUBSTRING`
- `SUM`
- `StreamMaterialize`
- `StreamProject`
- `StreamRowIdGen`
- `StreamSourceScan`
- `WITH`
- `file_name`
- `mv_user`
- `mv_user_more`
- `pb_alter_source_shared_test`
- `pk_columns`
- `pk_conflict`
- `row_id_index`
- `rw_sources`
- `source_inline`
- `src_user`
- `stream_key`
- `streaming_use_shared_source`
- `user_with_more_fields`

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
