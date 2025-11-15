# Documentation: time_window.slt.part

## File Metadata
- **Path:** `e2e_test/batch/basic/time_window.slt.part`
- **Type:** .part
- **Size:** 8420 characters, 259 lines
- **Language:** PART

## Original Source

```part
statement ok
SET RW_IMPLICIT_FLUSH TO true;

statement ok
create table t1 (row_id int, uid int, v int, created_at timestamp);

statement ok
insert into t1 values
    (1, 1, 4, '2022-01-01 10:00:00'),
    (2, 3, 3, '2022-01-01 10:05:00'),
    (3, 2, 2, '2022-01-01 10:14:00'),
    (4, 1, 1, '2022-01-01 10:22:00'),
    (5, 3, 5, '2022-01-01 10:33:00'),
    (6, 2, 7, '2022-01-01 10:42:00'),
    (7, 1, 6, '2022-01-01 10:51:00'),
    (8, 3, 8, '2022-01-01 11:02:00');

query IITTT
select row_id, uid, created_at, window_start, window_end
from tumble(t1, created_at, interval '30' minute) order by row_id, window_start;
----
1 1 2022-01-01 10:00:00 2022-01-01 10:00:00 2022-01-01 10:30:00
2 3 2022-01-01 10:05:00 2022-01-01 10:00:00 2022-01-01 10:30:00
3 2 2022-01-01 10:14:00 2022-01-01 10:00:00 2022-01-01 10:30:00
4 1 2022-01-01 10:22:00 2022-01-01 10:00:00 2022-01-01 10:30:00
5 3 2022-01-01 10:33:00 2022-01-01 10:30:00 2022-01-01 11:00:00
6 2 2022-01-01 10:42:00 2022-01-01 10:30:00 2022-01-01 11:00:00
7 1 2022-01-01 10:51:00 2022-01-01 10:30:00 2022-01-01 11:00:00
8 3 2022-01-01 11:02:00 2022-01-01 11:00:00 2022-01-01 11:30:00


query IITTT
select row_id, uid, created_at, window_start, window_end
from tumble(t1, created_at, interval '30' minute, interval '13' minute) order by row_id, window_start;
----
1 1 2022-01-01 10:00:00 2022-01-01 09:43:00 2022-01-01 10:13:00
2 3 2022-01-01 10:05:00 2022-01-01 09:43:00 2022-01-01 10:13:00
3 2 2022-01-01 10:14:00 2022-01-01 10:13:00 2022-01-01 10:43:00
4 1 2022-01-01 10:22:00 2022-01-01 10:13:00 2022-01-01 10:43:00
5 3 2022-01-01 10:33:00 2022-01-01 10:13:00 2022-01-01 10:43:00
6 2 2022-01-01 10:42:00 2022-01-01 10:13:00 2022-01-01 10:43:00
7 1 2022-01-01 10:51:00 2022-01-01 10:43:00 2022-01-01 11:13:00
8 3 2022-01-01 11:02:00 2022-01-01 10:43:00 2022-01-01 11:13:00


query IITTT
select row_id, uid, created_at, window_start, window_end
from hop(t1, created_at, interval '15' minute, interval '30' minute) order by row_id, window_start;
----
1 1 2022-01-01 10:00:00 2022-01-01 09:45:00 2022-01-01 10:15:00
1 1 2022-01-01 10:00:00 2022-01-01 10:00:00 2022-01-01 10:30:00
2 3 2022-01-01 10:05:00 2022-01-01 09:45:00 2022-01-01 10:15:00
2 3 2022-01-01 10:05:00 2022-01-01 10:00:00 2022-01-01 10:30:00
3 2 2022-01-01 10:14:00 2022-01-01 09:45:00 2022-01-01 10:15:00
3 2 2022-01-01 10:14:00 2022-01-01 10:00:00 2022-01-01 10:30:00
4 1 2022-01-01 10:22:00 2022-01-01 10:00:00 2022-01-01 10:30:00
4 1 2022-01-01 10:22:00 2022-01-01 10:15:00 2022-01-01 10:45:00
5 3 2022-01-01 10:33:00 2022-01-01 10:15:00 2022-01-01 10:45:00
5 3 2022-01-01 10:33:00 2022-01-01 10:30:00 2022-01-01 11:00:00
6 2 2022-01-01 10:42:00 2022-01-01 10:15:00 2022-01-01 10:45:00
6 2 2022-01-01 10:42:00 2022-01-01 10:30:00 2022-01-01 11:00:00
7 1 2022-01-01 10:51:00 2022-01-01 10:30:00 2022-01-01 11:00:00
7 1 2022-01-01 10:51:00 2022-01-01 10:45:00 2022-01-01 11:15:00
8 3 2022-01-01 11:02:00 2022-01-01 10:45:00 2022-01-01 11:15:00
8 3 2022-01-01 11:02:00 2022-01-01 11:00:00 2022-01-01 11:30:00

query IITTT
select row_id, uid, created_at, window_start, window_end
from hop(t1, created_at, interval '15' minute, interval '30' minute, interval '13' minute) order by row_id, window_start;
----
1 1 2022-01-01 10:00:00 2022-01-01 09:43:00 2022-01-01 10:13:00
1 1 2022-01-01 10:00:00 2022-01-01 09:58:00 2022-01-01 10:28:00
2 3 2022-01-01 10:05:00 2022-01-01 09:43:00 2022-01-01 10:13:00
2 3 2022-01-01 10:05:00 2022-01-01 09:58:00 2022-01-01 10:28:00
3 2 2022-01-01 10:14:00 2022-01-01 09:58:00 2022-01-01 10:28:00
3 2 2022-01-01 10:14:00 2022-01-01 10:13:00 2022-01-01 10:43:00
4 1 2022-01-01 10:22:00 2022-01-01 09:58:00 2022-01-01 10:28:00
4 1 2022-01-01 10:22:00 2022-01-01 10:13:00 2022-01-01 10:43:00
5 3 2022-01-01 10:33:00 2022-01-01 10:13:00 2022-01-01 10:43:00
5 3 2022-01-01 10:33:00 2022-01-01 10:28:00 2022-01-01 10:58:00
6 2 2022-01-01 10:42:00 2022-01-01 10:13:00 2022-01-01 10:43:00
6 2 2022-01-01 10:42:00 2022-01-01 10:28:00 2022-01-01 10:58:00
7 1 2022-01-01 10:51:00 2022-01-01 10:28:00 2022-01-01 10:58:00
7 1 2022-01-01 10:51:00 2022-01-01 10:43:00 2022-01-01 11:13:00
8 3 2022-01-01 11:02:00 2022-01-01 10:43:00 2022-01-01 11:13:00
8 3 2022-01-01 11:02:00 2022-01-01 10:58:00 2022-01-01 11:28:00

query IIT rowsort
select row_id, uid, created_at
from hop(t1, created_at, interval '15' minute, interval '30' minute);
----
1 1 2022-01-01 10:00:00
1 1 2022-01-01 10:00:00
2 3 2022-01-01 10:05:00
2 3 2022-01-01 10:05:00
3 2 2022-01-01 10:14:00
3 2 2022-01-01 10:14:00
4 1 2022-01-01 10:22:00
4 1 2022-01-01 10:22:00
5 3 2022-01-01 10:33:00
5 3 2022-01-01 10:33:00
6 2 2022-01-01 10:42:00
6 2 2022-01-01 10:42:00
7 1 2022-01-01 10:51:00
7 1 2022-01-01 10:51:00
8 3 2022-01-01 11:02:00
8 3 2022-01-01 11:02:00


query IIT rowsort
select row_id, uid, created_at
from hop(t1, created_at, interval '15' minute, interval '30' minute, interval '13' minute);
----
1 1 2022-01-01 10:00:00
1 1 2022-01-01 10:00:00
2 3 2022-01-01 10:05:00
2 3 2022-01-01 10:05:00
3 2 2022-01-01 10:14:00
3 2 2022-01-01 10:14:00
4 1 2022-01-01 10:22:00
4 1 2022-01-01 10:22:00
5 3 2022-01-01 10:33:00
5 3 2022-01-01 10:33:00
6 2 2022-01-01 10:42:00
6 2 2022-01-01 10:42:00
7 1 2022-01-01 10:51:00
7 1 2022-01-01 10:51:00
8 3 2022-01-01 11:02:00
8 3 2022-01-01 11:02:00


query IT
select sum(v), window_start
from tumble(t1, created_at, interval '30' minute)
group by window_start order by window_start;
----
10 2022-01-01 10:00:00
18 2022-01-01 10:30:00
 8 2022-01-01 11:00:00

query IT
select sum(v), window_start
from tumble(t1, created_at, interval '30' minute, interval '13' minute)
group by window_start order by window_start;
----
7 2022-01-01 09:43:00
15 2022-01-01 10:13:00
14 2022-01-01 10:43:00

query IIT
select uid, sum(v), window_start
from tumble(t1, created_at, interval '30' minute)
group by window_start, uid order by window_start, uid;
----
1 5 2022-01-01 10:00:00
2 2 2022-01-01 10:00:00
3 3 2022-01-01 10:00:00
1 6 2022-01-01 10:30:00
2 7 2022-01-01 10:30:00
3 5 2022-01-01 10:30:00
3 8 2022-01-01 11:00:00

query IIT
select uid, sum(v), window_start
from tumble(t1, created_at, interval '30' minute, interval '13' minute)
group by window_start, uid order by window_start, uid;
----
1 4 2022-01-01 09:43:00
3 3 2022-01-01 09:43:00
1 1 2022-01-01 10:13:00
2 9 2022-01-01 10:13:00
3 5 2022-01-01 10:13:00
1 6 2022-01-01 10:43:00
3 8 2022-01-01 10:43:00


query IT
select sum(v), window_start
from hop(t1, created_at, interval '15' minute, interval '30' minute)
group by window_start order by window_start;
----
 9 2022-01-01 09:45:00
10 2022-01-01 10:00:00
13 2022-01-01 10:15:00
18 2022-01-01 10:30:00
14 2022-01-01 10:45:00
 8 2022-01-01 11:00:00


query IT
select sum(v), window_start
from hop(t1, created_at, interval '15' minute, interval '30' minute, interval '13' minute)
group by window_start order by window_start;
----
7 2022-01-01 09:43:00
10 2022-01-01 09:58:00
15 2022-01-01 10:13:00
18 2022-01-01 10:28:00
14 2022-01-01 10:43:00
8 2022-01-01 10:58:00

query IIT
select uid, sum(v), window_start
from hop(t1, created_at, interval '15' minute, interval '30' minute)
group by window_start, uid order by window_start, uid;
----
1 4 2022-01-01 09:45:00
2 2 2022-01-01 09:45:00
3 3 2022-01-01 09:45:00
1 5 2022-01-01 10:00:00
2 2 2022-01-01 10:00:00
3 3 2022-01-01 10:00:00
1 1 2022-01-01 10:15:00
2 7 2022-01-01 10:15:00
3 5 2022-01-01 10:15:00
1 6 2022-01-01 10:30:00
2 7 2022-01-01 10:30:00
3 5 2022-01-01 10:30:00
1 6 2022-01-01 10:45:00
3 8 2022-01-01 10:45:00
3 8 2022-01-01 11:00:00



query IIT
select uid, sum(v), window_start
from hop(t1, created_at, interval '15' minute, interval '30' minute, interval '13' minute)
group by window_start, uid order by window_start, uid;
----
1 4 2022-01-01 09:43:00
3 3 2022-01-01 09:43:00
1 5 2022-01-01 09:58:00
2 2 2022-01-01 09:58:00
3 3 2022-01-01 09:58:00
1 1 2022-01-01 10:13:00
2 9 2022-01-01 10:13:00
3 5 2022-01-01 10:13:00
1 6 2022-01-01 10:28:00
2 7 2022-01-01 10:28:00
3 5 2022-01-01 10:28:00
1 6 2022-01-01 10:43:00
3 8 2022-01-01 10:43:00
3 8 2022-01-01 10:58:00

statement error
select * from hop(t1, created_at, interval '0', interval '1');

statement error
select * from hop(t1, created_at, interval '1', interval '-1');

statement error
select * from hop(t1, created_at, interval '-1', interval '1');

statement error
select * from hop(t1, created_at, interval '-1', interval '-1');

statement ok
drop table t1;

```

## High-Level Overview

This file (`time_window.slt.part`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 259
- Total characters: 8420
- Identifiers found: 8

### Extracted Identifiers

The following 8 identifiers were extracted from this file:

- `created_at`
- `hop`
- `row_id`
- `sum`
- `tumble`
- `values`
- `window_end`
- `window_start`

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
