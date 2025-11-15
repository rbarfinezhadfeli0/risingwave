# Documentation: insert.yaml

## File Metadata
- **Path:** `src/frontend/planner_test/tests/testdata/input/insert.yaml`
- **Type:** .yaml
- **Size:** 8047 characters, 281 lines
- **Language:** YAML

## Original Source

```yaml
- name: insert values on matching types
  sql: |
    create table t (v1 int, v2 int);
    insert into t values (22, 33), (44, 55);
  expected_outputs:
  - batch_plan
- name: insert values on assign-castable types
  sql: |
    create table t (v1 real, v2 int);
    insert into t values (22.33, '33'), (44, 55.0);
  expected_outputs:
  - batch_plan
- name: prohibit inserting different number of nulls per row
  sql: |
    create table t (v1 real, v2 int, v3 varchar);
    insert into t values (1, 2), (3, 4, 5);
  expected_outputs:
  - binder_error
- name: insert values with implicit null (single row)
  sql: |
    create table t (v1 real, v2 int, v3 varchar);
    insert into t values (1, 2);
  expected_outputs:
  - batch_plan
- name: insert values with implicit null (multiple rows)
  sql: |
    create table t (v1 real, v2 int, v3 varchar);
    insert into t values (1, 2), (3, 4);
  expected_outputs:
  - batch_plan
- name: implicit null user defined columns 1
  sql: |
    create table t (v1 int, v2 int);
    insert into t (v1) values (5);
  expected_outputs:
  - batch_plan
- name: implicit null user defined columns 2
  sql: |
    create table t (v1 int, v2 int);
    insert into t (v2) values (6);
  expected_outputs:
  - batch_plan
- name: implicit null user defined columns 3
  sql: |
    create table t (v1 int, v2 int, v3 int);
    insert into t (v3) values (6);
  expected_outputs:
  - batch_plan
- name: implicit null user defined columns 4
  sql: |
    create table t (v1 int, v2 int, v3 int);
    insert into t (v1) values (6);
  expected_outputs:
  - batch_plan
- name: implicit null user defined columns 5
  sql: |
    create table t (v1 int, v2 int, v3 int);
    insert into t (v2) values (6);
  expected_outputs:
  - batch_plan
- name: insert values on non-assign-castable types
  sql: |
    create table t (v1 real, v2 int);
    insert into t values (22.33, true);
  expected_outputs:
  - binder_error
- name: simple insert
  sql: |
    create table t (v1 int, v2 int);
    insert into t values (1, 2);
  expected_outputs:
  - batch_plan
- name: Invalid column name
  sql: |
    create table t (v1 int, v2 int);
    insert into t (v1, v3) values (1, 2);
  expected_outputs:
  - binder_error
- name: Invalid column name 2
  sql: |
    create table t (v1 int, v2 int);
    insert into t (v3, v1) values (1, 2);
  expected_outputs:
  - binder_error
- name: Duplicate column
  sql: |
    create table t (v1 int, v2 int);
    insert into t (v1, v1) values (1, 2);
  expected_outputs:
  - binder_error
- name: To many target columns
  sql: |
    create table t (v1 int, v2 int);
    insert into t (v1, v2) values (5);
  expected_outputs:
  - binder_error
- name: Not enough target columns
  sql: |
    create table t (v1 int, v2 int);
    insert into t (v1) values (5, 6);
  expected_outputs:
  - binder_error
- name: insert literal null
  sql: |
    create table t(v1 int);
    insert into t values(NULL);
  expected_outputs:
  - batch_plan
- name: insert values cast each expr rather than whole `VALUES` (compare with below)
  sql: |
    create table t (v1 time);
    insert into t values (timestamp '2020-01-01 01:02:03'), (time '03:04:05');
  expected_outputs:
  - batch_plan
- name: a `VALUES` without insert context may be invalid on its own (compare with above)
  sql: |
    create table t (v1 time);
    values (timestamp '2020-01-01 01:02:03'), (time '03:04:05');
  expected_outputs:
  - binder_error
- name: a `VALUES` with `limit` loses insert context (compare with 2 cases above)
  sql: |
    create table t (v1 time);
    insert into t values (timestamp '2020-01-01 01:02:03'), (time '03:04:05') limit 1;
  expected_outputs:
  - binder_error
- name: null in first row without insert context
  sql: |
    values (null), (1);
  expected_outputs:
  - batch_plan
- name: null in later rows without insert context
  sql: |
    values (1), (null), (2.3);
  expected_outputs:
  - batch_plan
- name: rows of different number of columns
  sql: |
    values (1), (2, 3);
  expected_outputs:
  - binder_error
- name: insert into select without cast
  sql: |
    create table t (v1 time);
    insert into t select v1 from t;
  expected_outputs:
  - batch_plan
- name: insert into select with cast
  sql: |
    create table t (v1 time, v2 int, v3 real);
    insert into t select timestamp '2020-01-01 01:02:03', 11, 4.5 from t;
  expected_outputs:
  - batch_plan
- name: insert into select with cast error
  sql: |
    create table t (v1 timestamp, v2 real);
    insert into t select time '01:02:03', 4.5 from t;
  expected_outputs:
  - binder_error
- name: insert into select mismatch columns length
  sql: |
    create table t (v1 int, v2 real);
    insert into t select 2, 3, 4.5 from t;
  expected_outputs:
  - binder_error
- name: insert with join
  sql: |
    create table t1 (a int, b int);
    create table t2 (c int, d int);
    create table t3 (e int, f int);
    insert into t1 select c, e from t2 join t3 on t2.d = t3.f
  expected_outputs:
  - batch_plan
- name: basic insert with returning
  sql: |
    create table t (a int, b int);
    insert into t values (0,1), (1,2) returning *, a, a+b;
  expected_outputs:
  - logical_plan
  - batch_plan
- name: insert with returning constant, should keep `Insert`
  sql: |
    create table t (v int);
    insert into t values (114) returning 514;
  expected_outputs:
  - logical_plan
  - batch_plan
- name: insert with select and returning
  sql: |
    create table t (a int, b int);
    insert into t select distinct * from t returning *, a, a+b;
  expected_outputs:
  - logical_plan
  - batch_plan
- name: insert with returning agg functions, should not run
  sql: |
    create table t (a int, b int);
    insert into t values (0,1), (1,2) returning sum(a);
  expected_outputs:
  - binder_error
- name: insert and specify all columns with values
  sql: |
    create table t (a int, b int);
    insert into t (b, a) values (1, 2);
  expected_outputs:
  - logical_plan
  - batch_plan
- name: insert and specify all columns with query
  sql: |
    create table t (a int, b int);
    explain (verbose true) insert into t (b, a) select * from t;
  expected_outputs:
  - explain_output
- name: insert and specify some columns with values
  sql: |
    create table t (a int, b int);
    explain (verbose true) insert into t (a) values (1), (2);
  expected_outputs:
  - explain_output
- name: insert and specify some columns with query
  sql: |
    create table t (a int, b int);
    insert into t (a) select b from t;
  expected_outputs:
  - logical_plan
  - batch_plan
- name: insert with less source columns from values
  sql: |
    create table t (a int, b int);
    insert into t values (1);
  expected_outputs:
  - batch_plan
  - logical_plan
- name: insert with less source columns from query
  sql: |
    create table t (a int, b int);
    insert into t select a from t;
  expected_outputs:
  - batch_plan
  - logical_plan
- name: insert with more source columns, reject
  sql: |
    create table t (a int, b int);
    insert into t values (1, 2, 3);
  expected_outputs:
  - binder_error
- name: insert with more source columns than target, reject
  sql: |
    create table t (a int, b int);
    insert into t (a) select * from t;
  expected_outputs:
  - binder_error
- name: insert to a table with default columns
  sql: |
    create table t (a int, b int default 2+3);
    insert into t values (1);
  expected_outputs:
  - batch_plan
  - logical_plan
- name: distributed insert
  sql: |
    set batch_enable_distributed_dml = true;
    create table t (a int, b int);
    insert into t select * from t;
  expected_outputs:
  - batch_distributed_plan
- name: test binding for insert select issue 15594
  sql: |
    create table t (a int);
    create table t2 (b int);
    insert into t select 1 as a from t2 group by a;
  expected_outputs:
  - batch_plan
- name: test binding for insert select issue 15594
  sql: |
    create table t (a int);
    create table t2 (b int);
    insert into t select 1 as a from t2 group by a returning a;
  expected_outputs:
    - batch_plan

```

## High-Level Overview

This file (`insert.yaml`) is part of the RisingWave repository.

### YAML Configuration

This is a YAML configuration file. YAML is a human-friendly data serialization standard.

## Detailed Analysis

### File Statistics
- Total lines: 281
- Total characters: 8047
- Identifiers found: 13

### Extracted Identifiers

The following 13 identifiers were extracted from this file:

- `batch_distributed_plan`
- `batch_enable_distributed_dml`
- `batch_plan`
- `binder_error`
- `context`
- `expected_outputs`
- `explain`
- `explain_output`
- `logical_plan`
- `null`
- `own`
- `sum`
- `values`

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
