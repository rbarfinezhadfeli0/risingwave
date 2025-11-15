# Documentation: asof_join.yaml

## File Metadata
- **Path:** `src/frontend/planner_test/tests/testdata/input/asof_join.yaml`
- **Type:** .yaml
- **Size:** 3764 characters, 111 lines
- **Language:** YAML

## Original Source

```yaml
- sql:
    CREATE TABLE t1(v1 varchar, v2 int, v3 int);
    CREATE TABLE t2(v1 varchar, v2 int, v3 int);
    SELECT * FROM t1 ASOF JOIN t2 ON t1.v1 = t2.v1;
  expected_outputs:
  - stream_error
  - batch_error

- sql:
    CREATE TABLE t1(v1 varchar, v2 int, v3 int);
    CREATE TABLE t2(v1 varchar, v2 int, v3 int);
    SELECT t1.v1 t1_v1, t1.v2 t1_v2, t2.v1 t2_v1, t2.v2 t2_v2 FROM t1 ASOF JOIN t2 ON t1.v1 = t2.v1 || 'a' and t1.v2 > t2.v2;
  expected_outputs:
  - stream_plan
  - batch_plan

- sql:
    CREATE TABLE t1(v1 varchar, v2 int, v3 int);
    CREATE TABLE t2(v1 varchar, v2 int, v3 int);
    SELECT t1.v1 t1_v1, t1.v2 t1_v2, t2.v1 t2_v1, t2.v2 t2_v2 FROM t1 ASOF LEFT JOIN t2 ON t1.v1 = t2.v1 and t1.v2 *2 < t2.v2;
  expected_outputs:
  - stream_plan
  - batch_plan

- sql:
    CREATE TABLE t1(v1 varchar, v2 int, v3 int);
    CREATE TABLE t2(v1 varchar, v2 int, v3 int);
    SELECT t1.v1 t1_v1, t1.v2 t1_v2, t2.v1 t2_v1, t2.v2 t2_v2 FROM t1 ASOF JOIN t2 ON t1.v1 = t2.v1 and t1.v2 *2 < t2.v2 where t1.v2 < 10 and t2.v2 < 10;
  expected_outputs:
    - stream_plan
    - batch_plan

- sql:
    CREATE TABLE t1(v1 varchar, v2 int, v3 int);
    CREATE TABLE t2(v1 varchar, v2 int, v3 int);
    SELECT t1.v1 t1_v1, t1.v2 t1_v2, t2.v1 t2_v1, t2.v2 t2_v2 FROM t1 ASOF LEFT JOIN t2 ON t1.v1 = t2.v1 and t1.v2 *2 < t2.v2 where t1.v2 < 10 and t2.v2 < 10;
  expected_outputs:
    - stream_plan
    - batch_plan

- sql:
    CREATE TABLE t1(v1 varchar, v2 int, v3 int);
    CREATE TABLE t2(v1 varchar, v2 int, v3 int);
    SELECT t1.v1 t1_v1, t1.v2 t1_v2, t2.v1 t2_v1, t2.v2 t2_v2 FROM t1 ASOF LEFT JOIN t2 ON t1.v1 = t2.v1 and t1.v2 *2 < t2.v2 and t1.v2 < 10 and t2.v2 < 10;
  expected_outputs:
    - stream_plan
    - batch_plan

- sql:
    CREATE TABLE t1(v1 varchar, v2 int, v3 int);
    CREATE TABLE t2(v1 varchar, v2 int, v3 int);
    SELECT t1.v1 t1_v1, t1.v2 t1_v2, t2.v1 t2_v1, t2.v2 t2_v2 FROM t1 ASOF JOIN t2 ON t1.v1 = t2.v1 and t1.v2 < t2.v2 and t1.v3 < t2.v3;
  expected_outputs:
  - stream_error
  - batch_error

- sql:
    CREATE TABLE t1(v1 varchar, v2 int, v3 int);
    CREATE TABLE t2(v1 varchar, v2 int, v3 int);
    SELECT t1.v1 t1_v1, t1.v2 t1_v2, t2.v1 t2_v1, t2.v2 t2_v2 FROM t1 ASOF JOIN t2 ON t1.v2 < t2.v2;
  expected_outputs:
  - stream_error
  - batch_error

# asof lookup join
- sql: |
    create table t (a int, b int);
    create table t2 (c int, d int);
    create index idx on t2(d) include (c);
    select * from t asof join t2 on t.b = t2.d and t.a < t2.c;
  expected_outputs:
  - batch_plan
- sql: |
    create table t (a int, b int);
    create table t2 (c int, d int);
    create index idx on t2(d) include (c);
    create index idx2 on t2(c, d);
    create index idx3 on t2(c) include(d);
    select * from t asof join t2 on t.a = t2.c and t.b < t2.d;
  expected_outputs:
  - batch_plan
- sql: |
    create table t (a int, b int);
    create table t2 (c int, d int);
    create index idx on t2(d) include (c);
    select * from t asof join t2 on t.b = t2.d;
  expected_outputs:
  - batch_error
- sql: |
    create table t (a int, b int);
    create table t2 (c int, d int);
    create index idx on t2(c, d);
    select * from t asof join t2 on t.b = t2.d and t.a = t2.c and t.a < t2.c;
  expected_outputs:
  - batch_plan
- name: test index join prefix lookup
  sql: |
    create table t (a int, b int);
    create table t2 (c int, d int);
    create index idx on t2(c, d) distributed by (c);
    select * from t asof join t2 on t.a = t2.c and t.b < t2.d;
  expected_outputs:
  - batch_plan
- name: shouldn't be a lookup join
  sql: |
    create table t(a int, b int);
    create index idx on t(a, b) distributed by (a);
    select * from t t1 asof join t t2 on t1.b = t2.b and t1.a < t2.a;
  expected_outputs:
  - batch_plan

```

## High-Level Overview

This file (`asof_join.yaml`) is part of the RisingWave repository.

### YAML Configuration

This is a YAML configuration file. YAML is a human-friendly data serialization standard.

## Detailed Analysis

### File Statistics
- Total lines: 111
- Total characters: 3764
- Identifiers found: 6

### Extracted Identifiers

The following 6 identifiers were extracted from this file:

- `batch_error`
- `batch_plan`
- `expected_outputs`
- `include`
- `stream_error`
- `stream_plan`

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
