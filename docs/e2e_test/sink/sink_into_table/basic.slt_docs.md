# Documentation: basic.slt

## File Metadata
- **Path:** `e2e_test/sink/sink_into_table/basic.slt`
- **Type:** .slt
- **Size:** 8200 characters, 524 lines
- **Language:** SLT

## Original Source

```slt
statement ok
SET RW_IMPLICIT_FLUSH TO true;

statement ok
create table t_simple (v1 int, v2 int);

statement error unsupported sink type table
create sink table_sink from t_simple with (connector = 'table');

statement ok
create table m_simple (v1 int primary key, v2 int);

statement ok
create sink s_simple_1 into m_simple as select v1, v2 from t_simple;

statement ok
drop sink s_simple_1;

statement ok
drop table t_simple;

statement ok
drop table m_simple;

# drop table with associated sink
statement ok
create table t_simple (v1 int, v2 int);

statement ok
create table m_simple (v1 int primary key, v2 int);

statement ok
create sink s_simple_1 into m_simple as select v1, v2 from t_simple;

statement ok
drop table m_simple;

statement ok
drop table t_simple;

# target table with row_id as primary key
statement ok
create table t_s1 (v1 int, v2 int);

statement ok
insert into t_s1 values (1, 11), (2, 12), (3, 13);

statement ok
create table t_row_id_as_primary_key (v1 int, v2 int, v3 int default 1000, v4 int as v1 + v2);

statement error Only append-only sinks can sink to a table without primary keys.
create sink s1 into t_row_id_as_primary_key as select v1, v2 from t_s1;

statement ok
create sink s1 into t_row_id_as_primary_key as select v1, v2 from t_s1 with (type = 'append-only', force_append_only = 'true');

statement ok
flush;

query IIII rowsort
select * from t_row_id_as_primary_key;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16

statement ok
insert into t_s1 values (4, 14), (5, 15), (6, 16);

query IIII rowsort
select * from t_row_id_as_primary_key;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16
4	14	1000	18
5	15	1000	20
6	16	1000	22

statement ok
insert into t_row_id_as_primary_key values (100, 100);

query IIII
select * from t_row_id_as_primary_key order by v1;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16
4	14	1000	18
5	15	1000	20
6	16	1000	22
100	100	1000	200

# test append only
statement ok
update t_s1 set v2 = 10 where v1 > 3;

query IIII
select * from t_row_id_as_primary_key order by v1, v2;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16
4	10	1000	14
4	14	1000	18
5	10	1000	15
5	15	1000	20
6	10	1000	16
6	16	1000	22
100	100	1000	200

statement ok
delete from t_s1;

query IIII
select * from t_row_id_as_primary_key order by v1,v2;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16
4	10	1000	14
4	14	1000	18
5	10	1000	15
5	15	1000	20
6	10	1000	16
6	16	1000	22
100	100	1000	200

statement ok
drop sink s1;

statement ok
drop table t_row_id_as_primary_key;

statement ok
drop table t_s1;


# target table with append only

statement ok
create table t_s2 (v1 int, v2 int);

statement ok
insert into t_s2 values (1, 11), (2, 12), (3, 13);

statement ok
create table t_append_only (v1 int, v2 int, v3 int default 1000, v4 int as v1 + v2) append only;

statement error Only append-only sinks can sink to a table without primary keys.
create sink s2 into t_append_only as select v1, v2 from t_s2;

statement ok
create sink s2 into t_append_only as select v1, v2 from t_s2 with (type = 'append-only', force_append_only = 'true');

statement ok
flush;

query IIII rowsort
select * from t_append_only;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16

statement ok
insert into t_s2 values (4, 14), (5, 15), (6, 16);

query IIII rowsort
select * from t_append_only;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16
4	14	1000	18
5	15	1000	20
6	16	1000	22

statement ok
insert into t_append_only values (100, 100);

query IIII
select * from t_append_only order by v1;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16
4	14	1000	18
5	15	1000	20
6	16	1000	22
100	100	1000	200

# test append only
statement ok
update t_s2 set v2 = 10 where v1 > 3;

query IIII
select * from t_append_only order by v1, v2;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16
4	10	1000	14
4	14	1000	18
5	10	1000	15
5	15	1000	20
6	10	1000	16
6	16	1000	22
100	100	1000	200

statement ok
delete from t_s2;

query IIII
select * from t_append_only order by v1,v2;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16
4	10	1000	14
4	14	1000	18
5	10	1000	15
5	15	1000	20
6	10	1000	16
6	16	1000	22
100	100	1000	200

statement ok
drop sink s2;

statement ok
drop table t_append_only;

statement ok
drop table t_s2;


# target table with primary key

statement ok
create table t_s3 (v1 int, v2 int);

statement ok
insert into t_s3 values (1, 11), (2, 12), (3, 13);

statement ok
create table t_primary_key (v1 int primary key, v2 int, v3 int default 1000, v4 int as v1 + v2);

statement ok
create sink s3 into t_primary_key as select v1, v2 from t_s3;

statement ok
flush;

query IIII rowsort
select * from t_primary_key;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16

statement ok
insert into t_s3 values (4, 14), (5, 15), (6, 16);

query IIII rowsort
select * from t_primary_key;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16
4	14	1000	18
5	15	1000	20
6	16	1000	22

statement ok
delete from t_s3 where v1 > 3;

query IIII rowsort
select * from t_primary_key;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16

statement ok
update t_s3 set v2 = 111 where v1 = 1;

query IIII rowsort
select * from t_primary_key;
----
1	111	1000	112
2	12	1000	14
3	13	1000	16

statement ok
insert into t_primary_key values (100, 100);

query IIII
select * from t_primary_key order by v1;
----
1	111	1000	112
2	12	1000	14
3	13	1000	16
100	100	1000	200

statement ok
delete from t_s3 where v1 > 3;

query IIII
select * from t_primary_key order by v1;
----
1	111	1000	112
2	12	1000	14
3	13	1000	16
100	100	1000	200

statement ok
drop sink s3;

statement ok
drop table t_primary_key;

statement ok
drop table t_s3;



# target table append only with primary key

statement ok
create table t_s3 (v1 int, v2 int) append only;

statement ok
insert into t_s3 values (1, 11), (2, 12), (3, 13);

statement ok
create table t_primary_key_append_only (v1 int primary key, v2 int, v3 int default 1000, v4 int as v1 + v2) APPEND ONLY;

statement ok
create sink s3 into t_primary_key_append_only as select v1, v2 from t_s3  with (type = 'append-only');


statement ok
flush;

query IIII rowsort
select * from t_primary_key_append_only order by v1;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16

statement ok
insert into t_s3 values (4, 14), (5, 15), (6, 16);

query IIII rowsort
select * from t_primary_key_append_only order by v1;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16
4	14	1000	18
5	15	1000	20
6	16	1000	22

statement ok
insert into t_primary_key_append_only values (100, 100);

query IIII
select * from t_primary_key_append_only order by v1;
----
1	11	1000	12
2	12	1000	14
3	13	1000	16
4	14	1000	18
5	15	1000	20
6	16	1000	22
100	100	1000	200

statement ok
drop sink s3;

statement ok
drop table t_primary_key_append_only;

statement ok
drop table t_s3;


# multi sinks

statement ok
create table t_a(v int primary key);

statement ok
insert into t_a values (1), (2), (3);

statement ok
create table t_b(v int primary key);

statement ok
insert into t_b values (3), (4), (5);

statement ok
create table t_c(v int primary key);

statement ok
insert into t_c values (5), (6), (7);

statement ok
create table t_m(v int primary key);

statement ok
create sink s_a into t_m as select v from t_a;

statement ok
create sink s_b into t_m as select v from t_b;

statement ok
create sink s_c into t_m as select v from t_c;

statement ok
flush;

query I rowsort
select * from t_m order by v;
----
1
2
3
4
5
6
7

statement ok
drop sink s_a;

statement ok
insert into t_b values (11), (12), (13);

query I
select * from t_m order by v;
----
1
2
3
4
5
6
7
11
12
13

statement ok
drop sink s_b;

statement ok
drop sink s_c;

statement ok
delete from t_m where v > 5;

query I
select * from t_m order by v;
----
1
2
3
4
5

statement ok
drop table t_a;

statement ok
drop table t_b;

statement ok
drop table t_c;

statement ok
drop table t_m;

# from view

statement ok
create table t_a(v int);

statement ok
insert into t_a values (1), (2), (3);

statement ok
create view v_a as select v from t_a;

statement ok
create table t_m(v int primary key);

statement ok
create sink s_a into t_m as select v from v_a;

statement ok
flush;

query I
select * from t_m order by v;
----
1
2
3

statement ok
drop sink s_a;

statement ok
drop view v_a;

statement ok
drop table t_m;

statement ok
drop table t_a;

```

## High-Level Overview

This file (`basic.slt`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 524
- Total characters: 8200
- Identifiers found: 23

### Extracted Identifiers

The following 23 identifiers were extracted from this file:

- `force_append_only`
- `m_simple`
- `row_id`
- `s_a`
- `s_b`
- `s_c`
- `t_a`
- `t_append_only`
- `t_b`
- `t_c`
- `t_m`
- `t_primary_key`
- `t_primary_key_append_only`
- `t_row_id_as_primary_key`
- `t_s1`
- `t_s2`
- `t_s3`
- `t_simple`
- `table`
- `table_sink`
- `v_a`
- `values`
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
