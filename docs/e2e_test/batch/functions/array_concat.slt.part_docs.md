# Documentation: array_concat.slt.part

## File Metadata
- **Path:** `e2e_test/batch/functions/array_concat.slt.part`
- **Type:** .part
- **Size:** 10297 characters, 725 lines
- **Language:** PART

## Original Source

```part
query T
select array[1,2,3] || array[4,5,6];
----
{1,2,3,4,5,6}

query T
select array[1,2,3] || 4;
----
{1,2,3,4}

query T
select 6 || array[7,8];
----
{6,7,8}

query T
select array[array[1,2]] || array[array[3,4]];
----
{{1,2},{3,4}}

query T
select array[array[1,2]] || array[3,4];
----
{{1,2},{3,4}}

query T
select array[1,2] || array[array[3,4]];
----
{{1,2},{3,4}}

query T
select '123'::varchar || array['abc'];
----
{123,abc}

query T
select array['abc'] || '123'::varchar;
----
{abc,123}

query T
select array[1]::smallint[] || array[1]::smallint[];
----
{1,1}

query T
select 1::smallint || array[1]::smallint[];
----
{1,1}

query T
select array[1]::smallint[] || 1::smallint;
----
{1,1}

query T
select array[1]::integer[] || array[1]::smallint[];
----
{1,1}

query T
select 1::integer || array[1]::smallint[];
----
{1,1}

query T
select array[1]::integer[] || 1::smallint;
----
{1,1}

query T
select array[1]::bigint[] || array[1]::smallint[];
----
{1,1}

query T
select 1::bigint || array[1]::smallint[];
----
{1,1}

query T
select array[1]::bigint[] || 1::smallint;
----
{1,1}

query T
select array[1]::numeric[] || array[1]::smallint[];
----
{1,1}

query T
select 1::numeric || array[1]::smallint[];
----
{1,1}

query T
select array[1]::numeric[] || 1::smallint;
----
{1,1}

query T
select array[1]::real[] || array[1]::smallint[];
----
{1,1}

query T
select 1::real || array[1]::smallint[];
----
{1,1}

query T
select array[1]::real[] || 1::smallint;
----
{1,1}

query T
select array[1]::smallint[] || array[1]::integer[];
----
{1,1}

query T
select 1::smallint || array[1]::integer[];
----
{1,1}

query T
select array[1]::smallint[] || 1::integer;
----
{1,1}

query T
select array[1]::integer[] || array[1]::integer[];
----
{1,1}

query T
select 1::integer || array[1]::integer[];
----
{1,1}

query T
select array[1]::integer[] || 1::integer;
----
{1,1}

query T
select array[1]::bigint[] || array[1]::integer[];
----
{1,1}

query T
select 1::bigint || array[1]::integer[];
----
{1,1}

query T
select array[1]::bigint[] || 1::integer;
----
{1,1}

query T
select array[1]::numeric[] || array[1]::integer[];
----
{1,1}

query T
select 1::numeric || array[1]::integer[];
----
{1,1}

query T
select array[1]::numeric[] || 1::integer;
----
{1,1}

query T
select array[1]::real[] || array[1]::integer[];
----
{1,1}

query T
select 1::real || array[1]::integer[];
----
{1,1}

query T
select array[1]::real[] || 1::integer;
----
{1,1}

query T
select array[1]::smallint[] || array[1]::bigint[];
----
{1,1}

query T
select 1::smallint || array[1]::bigint[];
----
{1,1}

query T
select array[1]::smallint[] || 1::bigint;
----
{1,1}

query T
select array[1]::integer[] || array[1]::bigint[];
----
{1,1}

query T
select 1::integer || array[1]::bigint[];
----
{1,1}

query T
select array[1]::integer[] || 1::bigint;
----
{1,1}

query T
select array[1]::bigint[] || array[1]::bigint[];
----
{1,1}

query T
select 1::bigint || array[1]::bigint[];
----
{1,1}

query T
select array[1]::bigint[] || 1::bigint;
----
{1,1}

query T
select array[1]::numeric[] || array[1]::bigint[];
----
{1,1}

query T
select 1::numeric || array[1]::bigint[];
----
{1,1}

query T
select array[1]::numeric[] || 1::bigint;
----
{1,1}

query T
select array[1]::real[] || array[1]::bigint[];
----
{1,1}

query T
select 1::real || array[1]::bigint[];
----
{1,1}

query T
select array[1]::real[] || 1::bigint;
----
{1,1}

query T
select array[1]::smallint[] || array[1]::numeric[];
----
{1,1}

query T
select 1::smallint || array[1]::numeric[];
----
{1,1}

query T
select array[1]::smallint[] || 1::numeric;
----
{1,1}

query T
select array[1]::integer[] || array[1]::numeric[];
----
{1,1}

query T
select 1::integer || array[1]::numeric[];
----
{1,1}

query T
select array[1]::integer[] || 1::numeric;
----
{1,1}

query T
select array[1]::bigint[] || array[1]::numeric[];
----
{1,1}

query T
select 1::bigint || array[1]::numeric[];
----
{1,1}

query T
select array[1]::bigint[] || 1::numeric;
----
{1,1}

query T
select array[1]::numeric[] || array[1]::numeric[];
----
{1,1}

query T
select 1::numeric || array[1]::numeric[];
----
{1,1}

query T
select array[1]::numeric[] || 1::numeric;
----
{1,1}

query T
select array[1]::real[] || array[1]::numeric[];
----
{1,1}

query T
select 1::real || array[1]::numeric[];
----
{1,1}

query T
select array[1]::real[] || 1::numeric;
----
{1,1}

query T
select array[1]::smallint[] || array[1]::real[];
----
{1,1}

query T
select 1::smallint || array[1]::real[];
----
{1,1}

query T
select array[1]::smallint[] || 1::real;
----
{1,1}

query T
select array[1]::integer[] || array[1]::real[];
----
{1,1}

query T
select 1::integer || array[1]::real[];
----
{1,1}

query T
select array[1]::integer[] || 1::real;
----
{1,1}

query T
select array[1]::bigint[] || array[1]::real[];
----
{1,1}

query T
select 1::bigint || array[1]::real[];
----
{1,1}

query T
select array[1]::bigint[] || 1::real;
----
{1,1}

query T
select array[1]::numeric[] || array[1]::real[];
----
{1,1}

query T
select 1::numeric || array[1]::real[];
----
{1,1}

query T
select array[1]::numeric[] || 1::real;
----
{1,1}

query T
select array[1]::real[] || array[1]::real[];
----
{1,1}

query T
select 1::real || array[1]::real[];
----
{1,1}

query T
select array[1]::real[] || 1::real;
----
{1,1}

query T
select array_append(array[1]::smallint[], 1::smallint);
----
{1,1}

query T
select array_append(array[1]::integer[], 1::smallint);
----
{1,1}

query T
select array_append(array[1]::bigint[], 1::smallint);
----
{1,1}

query T
select array_append(array[1]::numeric[], 1::smallint);
----
{1,1}

query T
select array_append(array[1]::real[], 1::smallint);
----
{1,1}

query T
select array_append(array[1]::smallint[], 1::integer);
----
{1,1}

query T
select array_append(array[1]::integer[], 1::integer);
----
{1,1}

query T
select array_append(array[1]::bigint[], 1::integer);
----
{1,1}

query T
select array_append(array[1]::numeric[], 1::integer);
----
{1,1}

query T
select array_append(array[1]::real[], 1::integer);
----
{1,1}

query T
select array_append(array[1]::smallint[], 1::bigint);
----
{1,1}

query T
select array_append(array[1]::integer[], 1::bigint);
----
{1,1}

query T
select array_append(array[1]::bigint[], 1::bigint);
----
{1,1}

query T
select array_append(array[1]::numeric[], 1::bigint);
----
{1,1}

query T
select array_append(array[1]::real[], 1::bigint);
----
{1,1}

query T
select array_append(array[1]::smallint[], 1::numeric);
----
{1,1}

query T
select array_append(array[1]::integer[], 1::numeric);
----
{1,1}

query T
select array_append(array[1]::bigint[], 1::numeric);
----
{1,1}

query T
select array_append(array[1]::numeric[], 1::numeric);
----
{1,1}

query T
select array_append(array[1]::real[], 1::numeric);
----
{1,1}

query T
select array_append(array[1]::smallint[], 1::real);
----
{1,1}

query T
select array_append(array[1]::integer[], 1::real);
----
{1,1}

query T
select array_append(array[1]::bigint[], 1::real);
----
{1,1}

query T
select array_append(array[1]::numeric[], 1::real);
----
{1,1}

query T
select array_append(array[1]::real[], 1::real);
----
{1,1}

query T
select array_prepend(1::smallint, array[1]::smallint[]);
----
{1,1}

query T
select array_prepend(1::integer, array[1]::smallint[]);
----
{1,1}

query T
select array_prepend(1::bigint, array[1]::smallint[]);
----
{1,1}

query T
select array_prepend(1::numeric, array[1]::smallint[]);
----
{1,1}

query T
select array_prepend(1::real, array[1]::smallint[]);
----
{1,1}

query T
select array_prepend(1::smallint, array[1]::integer[]);
----
{1,1}

query T
select array_prepend(1::integer, array[1]::integer[]);
----
{1,1}

query T
select array_prepend(1::bigint, array[1]::integer[]);
----
{1,1}

query T
select array_prepend(1::numeric, array[1]::integer[]);
----
{1,1}

query T
select array_prepend(1::real, array[1]::integer[]);
----
{1,1}

query T
select array_prepend(1::smallint, array[1]::bigint[]);
----
{1,1}

query T
select array_prepend(1::integer, array[1]::bigint[]);
----
{1,1}

query T
select array_prepend(1::bigint, array[1]::bigint[]);
----
{1,1}

query T
select array_prepend(1::numeric, array[1]::bigint[]);
----
{1,1}

query T
select array_prepend(1::real, array[1]::bigint[]);
----
{1,1}

query T
select array_prepend(1::smallint, array[1]::numeric[]);
----
{1,1}

query T
select array_prepend(1::integer, array[1]::numeric[]);
----
{1,1}

query T
select array_prepend(1::bigint, array[1]::numeric[]);
----
{1,1}

query T
select array_prepend(1::numeric, array[1]::numeric[]);
----
{1,1}

query T
select array_prepend(1::real, array[1]::numeric[]);
----
{1,1}

query T
select array_prepend(1::smallint, array[1]::real[]);
----
{1,1}

query T
select array_prepend(1::integer, array[1]::real[]);
----
{1,1}

query T
select array_prepend(1::bigint, array[1]::real[]);
----
{1,1}

query T
select array_prepend(1::numeric, array[1]::real[]);
----
{1,1}

query T
select array_prepend(1::real, array[1]::real[]);
----
{1,1}

query T
select array['2020-01-02 12:34:56 -11:00'::timestamp with time zone]::timestamp[] || '2020-01-01 12:34:56'::timestamp::date;
----
{"2020-01-02 23:34:56","2020-01-01 00:00:00"}

query T
select array_append(array['2020-01-02 12:34:56 -11:00'::timestamp with time zone]::timestamp[], '2020-01-01 12:34:56'::timestamp::date);
----
{"2020-01-02 23:34:56","2020-01-01 00:00:00"}

query T
select array_prepend('2020-01-01 12:34:56'::timestamp::date, array['2020-01-02 12:34:56 -11:00'::timestamp with time zone]::timestamp[]);
----
{"2020-01-01 00:00:00","2020-01-02 23:34:56"}

query T
select array_cat(array[1.2], array[array[1]]);
----
{{1.2},{1}}

query T
select array_cat(array[2], array[array[1]]);
----
{{2},{1}}

query T
select array_cat(array[array[2]], array[array[array[1]]]);
----
{{{2}},{{1}}}

query T
select array_cat(array[array[2.1]], array[array[array[1]]]);
----
{{{2.1}},{{1}}}

query T
select array_prepend(array[array[2]], array[array[array[1]]]);
----
{{{2}},{{1}}}

query T
select array_prepend(array[array[2.1]], array[array[array[1]]]);
----
{{{2.1}},{{1}}}

query T
select array_append(array[array[array[1]]], array[array[2]]);
----
{{{1}},{{2}}}

query T
select array_append(array[array[array[1]]], array[array[2.1]]);
----
{{{1}},{{2.1}}}

query T
select array_cat(array[array[2.1]], array[array[1]]);
----
{{2.1},{1}}

```

## High-Level Overview

This file (`array_concat.slt.part`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 725
- Total characters: 10297
- Identifiers found: 3

### Extracted Identifiers

The following 3 identifiers were extracted from this file:

- `array_append`
- `array_cat`
- `array_prepend`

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
