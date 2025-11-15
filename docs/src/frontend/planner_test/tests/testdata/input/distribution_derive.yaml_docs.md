# Documentation: distribution_derive.yaml

## File Metadata
- **Path:** `src/frontend/planner_test/tests/testdata/input/distribution_derive.yaml`
- **Type:** .yaml
- **Size:** 4795 characters, 242 lines
- **Language:** YAML

## Original Source

```yaml
- id: create_tables
  sql: |
    set rw_streaming_enable_delta_join = true;
    create table A      (k1 int, k2 int, k3 int, v int);
    create index Ak1   on A(k1) include(k1,k2,k3,v);
    create index Ak1k2 on A(k1,k2) include(k1,k2,k3,v);
    create table B      (k1 int, k2 int, k3 int, v int);
    create index Bk1   on B(k1) include(k1,k2,k3,v);
  expected_outputs: []
- id: A_join_B_onk1
  before:
  - create_tables
  sql: select A.v, B.v as Bv from A join B using(k1);
  expected_outputs:
  - stream_plan
  - batch_plan
  - stream_dist_plan
- id: Ak1_join_B_onk1
  before:
  - create_tables
  sql: select A.v, B.v as Bv from Ak1 as A join B using(k1)
  expected_outputs:
  - stream_plan
  - stream_dist_plan
  - batch_plan
- id: A_join_Bk1_onk1
  before:
  - create_tables
  sql: select A.v, B.v as Bv from A join Bk1 as B using(k1)
  expected_outputs:
  - batch_plan
  - stream_dist_plan
  - stream_plan
- id: Ak1_join_Bk1_onk1
  before:
  - create_tables
  sql: select A.v, B.v as Bv from Ak1 as A join Bk1 as B using(k1)
  expected_outputs:
  - stream_plan
  - batch_plan
  - stream_dist_plan
- id: aggk1_from_A
  before:
  - create_tables
  sql: |
    select max(v) as max_v
    from A
    group by k1;
  expected_outputs:
  - batch_plan
  - stream_plan
  - stream_dist_plan
- id: aggk1_from_Ak1
  before:
  - create_tables
  sql: |
    select max(v) as max_v
    from Ak1 as A
    group by k1;
  expected_outputs:
  - stream_plan
  - batch_plan
  - stream_dist_plan
- id: aggk1_from_Ak1k2
  before:
  - create_tables
  sql: |
    select max(v) as max_v
    from Ak1k2 as A
    group by k1;
  expected_outputs:
  - stream_plan
  - stream_dist_plan
  - batch_plan
- id: aggk2_from_Ak1k2
  before:
  - create_tables
  sql: |
    select max(v) as max_v
    from Ak1k2 as A
    group by k2;
  expected_outputs:
  - stream_plan
  - batch_plan
  - stream_dist_plan
- id: aggk1k2_from_Ak1k2
  before:
  - create_tables
  sql: |
    select sum(v) as sum_v
    from Ak1k2 as A
    group by k1, k2;
  expected_outputs:
  - batch_plan
  - stream_plan
  - stream_dist_plan
- id: aggk1k2_from_Ak1
  before:
  - create_tables
  sql: |
    select sum(v) as sum_v
    from Ak1 as A
    group by k1, k2;
  expected_outputs:
  - batch_plan
  - stream_dist_plan
  - stream_plan
- id: aggk1_from_aggk1
  before:
  - create_tables
  sql: |
    select
      max(num) as max_num
    from (
      select
        count(*) as num, k1
      from A
      group by k1
    )
    group by k1;
  expected_outputs:
  - batch_plan
  - stream_plan
  - stream_dist_plan
- id: aggk1_from_aggk1k2
  before:
  - create_tables
  sql: |
    select
      max(num) as max_num
    from (
      select
        count(*) as num, k1
      from A
      group by k1, k2
    )
    group by k1;
  expected_outputs:
  - stream_dist_plan
  - optimized_logical_plan_for_batch
  - batch_plan
  - stream_plan
  - logical_plan
- id: aggk2_from_aggk1k2
  before:
  - create_tables
  sql: |
    select
      max(num) as max_num
    from (
      select
        count(*) as num, k2
      from A
      group by k1, k2
    )
    group by k2;
  expected_outputs:
  - stream_dist_plan
  - logical_plan
  - optimized_logical_plan_for_batch
  - batch_plan
  - stream_plan
- id: aggk1k2_from_aggk1k2
  before:
  - create_tables
  sql: |
    select
      max(num) as max_num
    from (
      select
        count(*) as num, k1, k2
      from A
      group by k1, k2
    )
    group by k1, k2;
  expected_outputs:
  - stream_dist_plan
  - batch_plan
  - stream_plan
- id: Ak1_join_aggk1_onk1
  before:
  - create_tables
  sql: |
    with B as (
      select
        count(*) as num, k1
      from A
      group by k1
    )
    select A.v, B.num as Bv from Ak1 as A join B using(k1)
  expected_outputs:
  - stream_plan
  - logical_plan
  - stream_dist_plan
  - batch_plan
- id: aggk1_join_Ak1_onk1
  before:
  - create_tables
  sql: |
    with B as (
      select
        count(*) as num, k1
      from A
      group by k1
    )
    select A.v, B.num as Bv from B join Ak1 as A using(k1)
  expected_outputs:
  - logical_plan
  - batch_plan
  - stream_plan
  - stream_dist_plan
- id: aggk1_join_aggk1_onk1
  before:
  - create_tables
  sql: |
    with A as (
      select
        count(*) as num, k1
      from A
      group by k1
    ), B as (
      select
        count(*) as num, k1
      from B
      group by k1
    )
    select A.num, B.num as Bv from A join B using(k1)
  expected_outputs:
  - batch_plan
  - stream_plan
  - logical_plan
  - stream_dist_plan
- sql: |
    create table t1 (row_id int, uid int, v int, created_at timestamp);
    select * from hop(t1, created_at, interval '15' minute, interval '30' minute);
  expected_outputs:
  - stream_plan
  - optimized_logical_plan_for_batch
  - batch_plan
  - logical_plan
  - stream_dist_plan

```

## High-Level Overview

This file (`distribution_derive.yaml`) is part of the RisingWave repository.

### YAML Configuration

This is a YAML configuration file. YAML is a human-friendly data serialization standard.

## Detailed Analysis

### File Statistics
- Total lines: 242
- Total characters: 4795
- Identifiers found: 20

### Extracted Identifiers

The following 20 identifiers were extracted from this file:

- `batch_plan`
- `count`
- `create_tables`
- `created_at`
- `expected_outputs`
- `from`
- `hop`
- `include`
- `logical_plan`
- `max`
- `max_num`
- `max_v`
- `optimized_logical_plan_for_batch`
- `row_id`
- `rw_streaming_enable_delta_join`
- `stream_dist_plan`
- `stream_plan`
- `sum`
- `sum_v`
- `using`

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
