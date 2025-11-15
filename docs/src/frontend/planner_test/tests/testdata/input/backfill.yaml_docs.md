# Documentation: backfill.yaml

## File Metadata
- **Path:** `src/frontend/planner_test/tests/testdata/input/backfill.yaml`
- **Type:** .yaml
- **Size:** 5370 characters, 128 lines
- **Language:** YAML

## Original Source

```yaml
- name: "backfill order, no order, empty"
  sql: |
    create table t1(v1 int);
    select * from t1;
  expected_outputs:
    - stream_plan
    - backfill_order_plan
- name: "backfill order, auto, empty"
  sql: |
    create table t1(v1 int);
    select * from t1;
  expected_outputs:
    - stream_plan
    - backfill_order_plan
- name: "backfill order, auto, non-empty"
  sql: |
    create table t1(v1 int);
    create table t2(v2 int);
    select * from t1 join t2 on t1.v1 = t2.v2;
  expected_outputs:
    - stream_plan
    - backfill_order_plan
- name: "backfill order, fixed, non-empty"
  sql: |
    create table t1(v1 int);
    create table t2(v2 int);
    select * from t1 join t2 on t1.v1 = t2.v2;
  expected_outputs:
    - stream_plan
    - backfill_order_plan
- name: "backfill order, auto, bushy join"
  sql: |
    create table fact1(v1 int);
    create table fact2(v1 int);
    create table fact3(v1 int);
    create table fact4(v1 int);
    create table dim1(v1 int);
    create table dim2(v1 int);
    create table dim3(v1 int);
    create table dim4(v1 int);
    with
         joined1 as (select fact1.v1 from fact1 left join dim1 on fact1.v1 = dim1.v1),
         joined2 as (select fact2.v1 from fact2 left join dim2 on fact2.v1 = dim2.v1),
         joined3 as (select fact3.v1 from fact3 left join dim3 on fact3.v1 = dim3.v1),
         joined4 as (select fact4.v1 from fact4 left join dim4 on fact4.v1 = dim4.v1),
         joined12 as (select joined1.v1 from joined1 left join joined2 on joined1.v1 = joined2.v1),
         joined34 as (select joined3.v1 from joined3 left join joined4 on joined3.v1 = joined4.v1),
         joined1234 as (select joined12.v1 from joined12 left join joined34 on joined12.v1 = joined34.v1)
    select * from joined1234;
  expected_outputs:
    - stream_plan
    - backfill_order_plan
- name: backfill order, auto, union, empty
  sql: |
    create table t1(v1 int);
    create table t2(v2 int);
    select * from (select * from t1 union all select * from t2);
  expected_outputs:
    - stream_plan
    - backfill_order_plan
- name: backfill order, auto, union with join, non-empty
  sql: |
    create table fact1(v1 int);
    create table fact2(v1 int);
    create table fact3(v1 int);
    create table fact4(v1 int);
    create table dim1(v1 int);
    create table dim2(v1 int);
    create table dim3(v1 int);
    create table dim4(v1 int);
    with
         joined1 as (select fact1.v1 from fact1 left join dim1 on fact1.v1 = dim1.v1),
         joined2 as (select fact2.v1 from fact2 left join dim2 on fact2.v1 = dim2.v1),
         joined3 as (select fact3.v1 from fact3 left join dim3 on fact3.v1 = dim3.v1),
         joined4 as (select fact4.v1 from fact4 left join dim4 on fact4.v1 = dim4.v1),
         union12 as (select joined1.v1 from joined1 union all select joined2.v1 from joined2),
         union34 as (select joined3.v1 from joined3 union all select joined4.v1 from joined4),
         joined1234 as (select union12.v1 from union12 left join union34 on union12.v1 = union34.v1)
    select * from joined1234;
  expected_outputs:
    - stream_plan
    - backfill_order_plan
- name: backfill order, auto, union with join, test explain
  sql: |
    create table fact1(v1 int);
    create table fact2(v1 int);
    create table fact3(v1 int);
    create table fact4(v1 int);
    create table dim1(v1 int);
    create table dim2(v1 int);
    create table dim3(v1 int);
    create table dim4(v1 int);
    explain(backfill, format dot) create materialized view m1 with (backfill_order = auto)
    as with
         joined1 as (select fact1.v1 from fact1 left join dim1 on fact1.v1 = dim1.v1),
         joined2 as (select fact2.v1 from fact2 left join dim2 on fact2.v1 = dim2.v1),
         joined3 as (select fact3.v1 from fact3 left join dim3 on fact3.v1 = dim3.v1),
         joined4 as (select fact4.v1 from fact4 left join dim4 on fact4.v1 = dim4.v1),
         union12 as (select joined1.v1 from joined1 union all select joined2.v1 from joined2),
         union34 as (select joined3.v1 from joined3 union all select joined4.v1 from joined4),
         joined1234 as (select union12.v1 from union12 left join union34 on union12.v1 = union34.v1)
    select * from joined1234;
  expected_outputs:
    - explain_output
- name: |
    Test backfill order, auto, stream share cycle.
    For auto derived backfill order with cycle, it should not return any order plan, and return a NOTICE
    to the user.
  sql: |
    create table fact1(v1 int);
    create table fact2(v1 int);
    create table fact3(v1 int);
    create table fact4(v1 int);
    create table dim1(v1 int);
    create table dim2(v1 int);
    create table dim3(v1 int);
    create table dim4(v1 int);
    with
        joined1 as (select fact1.v1 from fact1 left join dim1 on fact1.v1 = dim1.v1),
        joined2 as (select fact2.v1 from fact2 left join dim2 on fact2.v1 = dim2.v1),
        joined3 as (select fact3.v1 from fact3 left join dim3 on fact3.v1 = dim3.v1),
        joined12 as (select joined1.v1 from joined1 left join joined2 on joined1.v1 = joined2.v1),
        joined13 as (select joined1.v1 from joined1 left join joined3 on joined1.v1 = joined3.v1),
        joined1213 as (select joined12.v1 from joined12 left join joined13 on joined12.v1 = joined13.v1)
    select * from joined1213;
  expected_outputs:
    - stream_plan
    - backfill_order_plan
```

## High-Level Overview

This file (`backfill.yaml`) is part of the RisingWave repository.

### YAML Configuration

This is a YAML configuration file. YAML is a human-friendly data serialization standard.

## Detailed Analysis

### File Statistics
- Total lines: 128
- Total characters: 5370
- Identifiers found: 16

### Extracted Identifiers

The following 16 identifiers were extracted from this file:

- `backfill_order`
- `backfill_order_plan`
- `dim1`
- `dim2`
- `dim3`
- `dim4`
- `expected_outputs`
- `explain`
- `explain_output`
- `fact1`
- `fact2`
- `fact3`
- `fact4`
- `from`
- `stream_plan`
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
