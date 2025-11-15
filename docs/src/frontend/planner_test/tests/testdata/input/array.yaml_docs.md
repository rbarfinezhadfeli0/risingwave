# Documentation: array.yaml

## File Metadata
- **Path:** `src/frontend/planner_test/tests/testdata/input/array.yaml`
- **Type:** .yaml
- **Size:** 5936 characters, 240 lines
- **Language:** YAML

## Original Source

```yaml
- sql: |
    values (ARRAY['foo', 'bar']);
  expected_outputs:
  - batch_plan
  - logical_plan
- sql: |
    values (ARRAY[1, 2+3, 4*5+1]);
  expected_outputs:
  - batch_plan
  - logical_plan
- sql: |
    create table t (v1 int);
    select (ARRAY[1, v1]) from t;
  expected_outputs:
  - logical_plan
  - batch_plan
- sql: |
    select ARRAY[null];
  expected_outputs:
  - logical_plan
- sql: |
    select ARRAY[];
  expected_outputs:
  - binder_error
- sql: |
    select ARRAY[]::int[];
  expected_outputs:
  - logical_plan
- sql: |
    select ARRAY[]::int[][];
  expected_outputs:
  - logical_plan
- sql: |
    select ARRAY[]::int;
  expected_outputs:
  - binder_error
- sql: |
    select ARRAY[]::timestamptz[];
  expected_outputs:
  - logical_plan
  - batch_plan
  - stream_plan
- sql: |
    select ARRAY[]::STRUCT<f1 INT>[];
  expected_outputs:
  - logical_plan
  - batch_plan
  - stream_plan
- sql: |
    select array_cat(array[66], array[123]);
  expected_outputs:
  - batch_plan
  - logical_plan
- sql: |
    select array_cat(array[array[66]], array[233]);
  expected_outputs:
  - logical_plan
  - batch_plan
- sql: |
    select array_cat(array[233], array[array[66]]);
  expected_outputs:
  - batch_plan
  - logical_plan
- sql: |
    select array_cat(array[233], array[array[array[66]]]);
  expected_outputs:
  - binder_error
- sql: |
    select array_cat(array[233], 123);
  expected_outputs:
  - binder_error
- sql: |
    select array_cat(123, array[233]);
  expected_outputs:
  - binder_error
- sql: |
    select array_cat(null, null);
  name: array_cat(unknown as text[], unknown as text[]) -> text[]
  expected_outputs:
  - batch_plan
- sql: |
    select array_cat('{a}', '{b}');
  name: array_cat(unknown as text[], unknown as text[]) -> text[]
  expected_outputs:
  - batch_plan
- sql: |
    select array_cat('{a}', '{"{b}"}') = array['a', '{b}'];
  name: array_cat(unknown as text[], unknown as text[]) -> text[]
  expected_outputs:
  - batch_plan
- sql: |
    select array_cat('{1}', array[2]);
  name: array_cat(unknown as int[], int[]) -> int[]
  expected_outputs:
  - batch_plan
- sql: |
    select array_cat('{1}', 2);
  name: array_cat(unknown, int) -> err
  expected_outputs:
  - binder_error
- sql: |
    select array_append(array[66], 123);
  expected_outputs:
  - batch_plan
  - logical_plan
- sql: |
    select array_append(123, 234);
  expected_outputs:
  - binder_error
- sql: |
    /* Combining multidimensional arrays as such is supported beyond what PostgresSQL allows */
    select array_append(array[array[66]], array[233]);
  expected_outputs:
  - logical_plan
- sql: |
    select array_append(null, null);
  name: array_append(unknown as text[], unknown as text) -> text[]
  expected_outputs:
  - batch_plan
- sql: |
    select array_append('{a}', 'b');
  name: array_append(unknown as text[], unknown as text) -> text[]
  expected_outputs:
  - batch_plan
- sql: |
    select array_append(null, 2);
  name: array_append(unknown as int[], int) -> int[]
  expected_outputs:
  - batch_plan
- sql: |
    select array_append(array[1], null);
  name: array_append(int[], unknown as int) -> int[]
  expected_outputs:
  - batch_plan
- sql: |
    select array_prepend(123, array[66]);
  expected_outputs:
  - batch_plan
  - logical_plan
- sql: |
    select array_prepend(123, 234);
  expected_outputs:
  - binder_error
- sql: |
    select array_prepend(array[233], array[array[66]]);
  expected_outputs:
  - logical_plan
- name: array_contains(int[], int[]) -> bool
  sql: select array[1,2] @> array[2,3];
  expected_outputs:
  - logical_plan
- name: array_contains(int[][], int[]) -> bool
  sql: select array[[1,2]] @> array[2,3];
  expected_outputs:
  - logical_plan
- name: array_contains(int[], int) -> bool
  sql: select array[1,2] @> 2;
  expected_outputs:
  - binder_error
- name: array_contains(int[], varchar[]) -> bool
  sql: select array[2,3] @> array['1'];
  expected_outputs:
  - binder_error
- name: array_contains(int[][], varchar[][]) -> bool
  sql: select array[array[1,2]] @> array[array['2','3']];
  expected_outputs:
  - binder_error
- name: any contains(null, null) -> bool
  sql: select '{}' @> '{}';
  expected_outputs:
  - binder_error
- name: string from/to varchar[] in implicit context
  sql: |
    values (array['a', 'b']), ('{c,' || 'd}');
  expected_outputs:
  - binder_error
- name: string to varchar[] in assign context
  sql: |
    create table t (v1 varchar[]);
    insert into t values ('{c,' || 'd}');
  expected_outputs:
  - binder_error
- name: string to varchar[] in explicit context
  sql: |
    select ('{c,' || 'd}')::varchar[];
  expected_outputs:
  - logical_plan
- name: unknown to varchar[] in implicit context
  sql: |
    values (array['a', 'b']), ('{c,d}');
  expected_outputs:
  - logical_plan
- name: unknown to varchar[] in assign context
  sql: |
    create table t (v1 varchar[]);
    insert into t values ('{c,d}');
  expected_outputs:
  - logical_plan
- name: unknown to varchar[] in explicit context
  sql: |
    select ('{c,d}')::varchar[];
  expected_outputs:
  - logical_plan
- name: varchar[] to string in assign context
  sql: |
    create table t (v1 varchar);
    insert into t values (array['a', 'b']);
  expected_outputs:
  - logical_plan
- name: varchar[] to string in explicit context
  sql: |
    select array['a', 'b']::varchar;
  expected_outputs:
  - logical_plan
- name: bool[] cast in explicit context
  sql: |
    select array[1, true]::bool[];
  expected_outputs:
  - logical_plan
- name: bool[][] cast in explicit context
  sql: |
    select array[array[1, true]]::bool[][];
  expected_outputs:
  - logical_plan
- name: compare with null
  sql: |
    select null = array[1];
  expected_outputs:
  - logical_plan
- name: compare with literal
  sql: |
    select array[1] = '{1}';
  expected_outputs:
  - logical_plan
- name: compare with different type
  sql: |
    select array[1] = array[1.2];
  expected_outputs:
  - binder_error

```

## High-Level Overview

This file (`array.yaml`) is part of the RisingWave repository.

### YAML Configuration

This is a YAML configuration file. YAML is a human-friendly data serialization standard.

## Detailed Analysis

### File Statistics
- Total lines: 240
- Total characters: 5936
- Identifiers found: 13

### Extracted Identifiers

The following 13 identifiers were extracted from this file:

- `array_append`
- `array_cat`
- `array_contains`
- `array_prepend`
- `batch_plan`
- `binder_error`
- `contains`
- `expected_outputs`
- `logical_plan`
- `select`
- `sql`
- `stream_plan`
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
