# Documentation: errors.out

## File Metadata
- **Path:** `src/tests/regress/data/expected/errors.out`
- **Type:** .out
- **Size:** 12740 characters, 448 lines
- **Language:** OUT

## Original Source

```out
--
-- ERRORS
--
-- bad in postquel, but ok in PostgreSQL
select 1;
 ?column? 
----------
        1
(1 row)

--
-- UNSUPPORTED STUFF
-- doesn't work
-- notify pg_class
--
--
-- SELECT
-- this used to be a syntax error, but now we allow an empty target list
select;
--
(1 row)

-- no such relation
select * from nonesuch;
ERROR:  relation "nonesuch" does not exist
LINE 1: select * from nonesuch;
                      ^
-- bad name in target list
select nonesuch from pg_database;
ERROR:  column "nonesuch" does not exist
LINE 1: select nonesuch from pg_database;
               ^
-- empty distinct list isn't OK
select distinct from pg_database;
ERROR:  syntax error at or near "from"
LINE 1: select distinct from pg_database;
                        ^
-- bad attribute name on lhs of operator
select * from pg_database where nonesuch = pg_database.datname;
ERROR:  column "nonesuch" does not exist
LINE 1: select * from pg_database where nonesuch = pg_database.datna...
                                        ^
-- bad attribute name on rhs of operator
select * from pg_database where pg_database.datname = nonesuch;
ERROR:  column "nonesuch" does not exist
LINE 1: ...ect * from pg_database where pg_database.datname = nonesuch;
                                                              ^
-- bad attribute name in select distinct on
select distinct on (foobar) * from pg_database;
ERROR:  column "foobar" does not exist
LINE 1: select distinct on (foobar) * from pg_database;
                            ^
-- grouping with FOR UPDATE
select null from pg_database group by datname for update;
ERROR:  FOR UPDATE is not allowed with GROUP BY clause
select null from pg_database group by grouping sets (()) for update;
ERROR:  FOR UPDATE is not allowed with GROUP BY clause
--
-- DELETE
-- missing relation name (this had better not wildcard!)
delete from;
ERROR:  syntax error at or near ";"
LINE 1: delete from;
                   ^
-- no such relation
delete from nonesuch;
ERROR:  relation "nonesuch" does not exist
LINE 1: delete from nonesuch;
                    ^
--
-- DROP
-- missing relation name (this had better not wildcard!)
drop table;
ERROR:  syntax error at or near ";"
LINE 1: drop table;
                  ^
-- no such relation
drop table nonesuch;
ERROR:  table "nonesuch" does not exist
--
-- ALTER TABLE
-- relation renaming
-- missing relation name
alter table rename;
ERROR:  syntax error at or near ";"
LINE 1: alter table rename;
                          ^
-- no such relation
alter table nonesuch rename to newnonesuch;
ERROR:  relation "nonesuch" does not exist
-- no such relation
alter table nonesuch rename to stud_emp;
ERROR:  relation "nonesuch" does not exist
-- conflict
alter table stud_emp rename to aggtest;
ERROR:  relation "aggtest" already exists
-- self-conflict
alter table stud_emp rename to stud_emp;
ERROR:  relation "stud_emp" already exists
-- attribute renaming
-- no such relation
alter table nonesuchrel rename column nonesuchatt to newnonesuchatt;
ERROR:  relation "nonesuchrel" does not exist
-- no such attribute
alter table emp rename column nonesuchatt to newnonesuchatt;
ERROR:  column "nonesuchatt" does not exist
-- conflict
alter table emp rename column salary to manager;
ERROR:  column "manager" of relation "stud_emp" already exists
-- conflict
alter table emp rename column salary to ctid;
ERROR:  column name "ctid" conflicts with a system column name
--
-- TRANSACTION STUFF
-- not in a xact
abort;
WARNING:  there is no transaction in progress
-- not in a xact
end;
WARNING:  there is no transaction in progress
--
-- CREATE AGGREGATE
-- sfunc/finalfunc type disagreement
create aggregate newavg2 (sfunc = int4pl,
			  basetype = int4,
			  stype = int4,
			  finalfunc = int2um,
			  initcond = '0');
ERROR:  function int2um(integer) does not exist
-- left out basetype
create aggregate newcnt1 (sfunc = int4inc,
			  stype = int4,
			  initcond = '0');
ERROR:  aggregate input type must be specified
--
-- DROP INDEX
-- missing index name
drop index;
ERROR:  syntax error at or near ";"
LINE 1: drop index;
                  ^
-- bad index name
drop index 314159;
ERROR:  syntax error at or near "314159"
LINE 1: drop index 314159;
                   ^
-- no such index
drop index nonesuch;
ERROR:  index "nonesuch" does not exist
--
-- DROP AGGREGATE
-- missing aggregate name
drop aggregate;
ERROR:  syntax error at or near ";"
LINE 1: drop aggregate;
                      ^
-- missing aggregate type
drop aggregate newcnt1;
ERROR:  syntax error at or near ";"
LINE 1: drop aggregate newcnt1;
                              ^
-- bad aggregate name
drop aggregate 314159 (int);
ERROR:  syntax error at or near "314159"
LINE 1: drop aggregate 314159 (int);
                       ^
-- bad aggregate type
drop aggregate newcnt (nonesuch);
ERROR:  type "nonesuch" does not exist
-- no such aggregate
drop aggregate nonesuch (int4);
ERROR:  aggregate nonesuch(integer) does not exist
-- no such aggregate for type
drop aggregate newcnt (float4);
ERROR:  aggregate newcnt(real) does not exist
--
-- DROP FUNCTION
-- missing function name
drop function ();
ERROR:  syntax error at or near "("
LINE 1: drop function ();
                      ^
-- bad function name
drop function 314159();
ERROR:  syntax error at or near "314159"
LINE 1: drop function 314159();
                      ^
-- no such function
drop function nonesuch();
ERROR:  function nonesuch() does not exist
--
-- DROP TYPE
-- missing type name
drop type;
ERROR:  syntax error at or near ";"
LINE 1: drop type;
                 ^
-- bad type name
drop type 314159;
ERROR:  syntax error at or near "314159"
LINE 1: drop type 314159;
                  ^
-- no such type
drop type nonesuch;
ERROR:  type "nonesuch" does not exist
--
-- DROP OPERATOR
-- missing everything
drop operator;
ERROR:  syntax error at or near ";"
LINE 1: drop operator;
                     ^
-- bad operator name
drop operator equals;
ERROR:  syntax error at or near ";"
LINE 1: drop operator equals;
                            ^
-- missing type list
drop operator ===;
ERROR:  syntax error at or near ";"
LINE 1: drop operator ===;
                         ^
-- missing parentheses
drop operator int4, int4;
ERROR:  syntax error at or near ","
LINE 1: drop operator int4, int4;
                          ^
-- missing operator name
drop operator (int4, int4);
ERROR:  syntax error at or near "("
LINE 1: drop operator (int4, int4);
                      ^
-- missing type list contents
drop operator === ();
ERROR:  syntax error at or near ")"
LINE 1: drop operator === ();
                           ^
-- no such operator
drop operator === (int4);
ERROR:  missing argument
LINE 1: drop operator === (int4);
                               ^
HINT:  Use NONE to denote the missing argument of a unary operator.
-- no such operator by that name
drop operator === (int4, int4);
ERROR:  operator does not exist: integer === integer
-- no such type1
drop operator = (nonesuch);
ERROR:  missing argument
LINE 1: drop operator = (nonesuch);
                                 ^
HINT:  Use NONE to denote the missing argument of a unary operator.
-- no such type1
drop operator = ( , int4);
ERROR:  syntax error at or near ","
LINE 1: drop operator = ( , int4);
                          ^
-- no such type1
drop operator = (nonesuch, int4);
ERROR:  type "nonesuch" does not exist
-- no such type2
drop operator = (int4, nonesuch);
ERROR:  type "nonesuch" does not exist
-- no such type2
drop operator = (int4, );
ERROR:  syntax error at or near ")"
LINE 1: drop operator = (int4, );
                               ^
--
-- DROP RULE
-- missing rule name
drop rule;
ERROR:  syntax error at or near ";"
LINE 1: drop rule;
                 ^
-- bad rule name
drop rule 314159;
ERROR:  syntax error at or near "314159"
LINE 1: drop rule 314159;
                  ^
-- no such rule
drop rule nonesuch on noplace;
ERROR:  relation "noplace" does not exist
-- these postquel variants are no longer supported
drop tuple rule nonesuch;
ERROR:  syntax error at or near "tuple"
LINE 1: drop tuple rule nonesuch;
             ^
drop instance rule nonesuch on noplace;
ERROR:  syntax error at or near "instance"
LINE 1: drop instance rule nonesuch on noplace;
             ^
drop rewrite rule nonesuch;
ERROR:  syntax error at or near "rewrite"
LINE 1: drop rewrite rule nonesuch;
             ^
--
-- Check that division-by-zero is properly caught.
--
select 1/0;
ERROR:  division by zero
select 1::int8/0;
ERROR:  division by zero
select 1/0::int8;
ERROR:  division by zero
select 1::int2/0;
ERROR:  division by zero
select 1/0::int2;
ERROR:  division by zero
select 1::numeric/0;
ERROR:  division by zero
select 1/0::numeric;
ERROR:  division by zero
select 1::float8/0;
ERROR:  division by zero
select 1/0::float8;
ERROR:  division by zero
select 1::float4/0;
ERROR:  division by zero
select 1/0::float4;
ERROR:  division by zero
--
-- Test psql's reporting of syntax error location
--
xxx;
ERROR:  syntax error at or near "xxx"
LINE 1: xxx;
        ^
CREATE foo;
ERROR:  syntax error at or near "foo"
LINE 1: CREATE foo;
               ^
CREATE TABLE ;
ERROR:  syntax error at or near ";"
LINE 1: CREATE TABLE ;
                     ^
CREATE TABLE
\g
ERROR:  syntax error at end of input
LINE 1: CREATE TABLE
                    ^
INSERT INTO foo VALUES(123) foo;
ERROR:  syntax error at or near "foo"
LINE 1: INSERT INTO foo VALUES(123) foo;
                                    ^
INSERT INTO 123
VALUES(123);
ERROR:  syntax error at or near "123"
LINE 1: INSERT INTO 123
                    ^
INSERT INTO foo
VALUES(123) 123
;
ERROR:  syntax error at or near "123"
LINE 2: VALUES(123) 123
                    ^
-- with a tab
CREATE TABLE foo
  (id INT4 UNIQUE NOT NULL, id2 TEXT NOT NULL PRIMARY KEY,
	id3 INTEGER NOT NUL,
   id4 INT4 UNIQUE NOT NULL, id5 TEXT UNIQUE NOT NULL);
ERROR:  syntax error at or near "NUL"
LINE 3:  id3 INTEGER NOT NUL,
                         ^
-- long line to be truncated on the left
CREATE TABLE foo(id INT4 UNIQUE NOT NULL, id2 TEXT NOT NULL PRIMARY KEY, id3 INTEGER NOT NUL,
id4 INT4 UNIQUE NOT NULL, id5 TEXT UNIQUE NOT NULL);
ERROR:  syntax error at or near "NUL"
LINE 1: ...OT NULL, id2 TEXT NOT NULL PRIMARY KEY, id3 INTEGER NOT NUL,
                                                                   ^
-- long line to be truncated on the right
CREATE TABLE foo(
id3 INTEGER NOT NUL, id4 INT4 UNIQUE NOT NULL, id5 TEXT UNIQUE NOT NULL, id INT4 UNIQUE NOT NULL, id2 TEXT NOT NULL PRIMARY KEY);
ERROR:  syntax error at or near "NUL"
LINE 2: id3 INTEGER NOT NUL, id4 INT4 UNIQUE NOT NULL, id5 TEXT UNIQ...
                        ^
-- long line to be truncated both ways
CREATE TABLE foo(id INT4 UNIQUE NOT NULL, id2 TEXT NOT NULL PRIMARY KEY, id3 INTEGER NOT NUL, id4 INT4 UNIQUE NOT NULL, id5 TEXT UNIQUE NOT NULL);
ERROR:  syntax error at or near "NUL"
LINE 1: ...L, id2 TEXT NOT NULL PRIMARY KEY, id3 INTEGER NOT NUL, id4 I...
                                                             ^
-- long line to be truncated on the left, many lines
CREATE
TEMPORARY
TABLE
foo(id INT4 UNIQUE NOT NULL, id2 TEXT NOT NULL PRIMARY KEY, id3 INTEGER NOT NUL,
id4 INT4
UNIQUE
NOT
NULL,
id5 TEXT
UNIQUE
NOT
NULL)
;
ERROR:  syntax error at or near "NUL"
LINE 4: ...OT NULL, id2 TEXT NOT NULL PRIMARY KEY, id3 INTEGER NOT NUL,
                                                                   ^
-- long line to be truncated on the right, many lines
CREATE
TEMPORARY
TABLE
foo(
id3 INTEGER NOT NUL, id4 INT4 UNIQUE NOT NULL, id5 TEXT UNIQUE NOT NULL, id INT4 UNIQUE NOT NULL, id2 TEXT NOT NULL PRIMARY KEY)
;
ERROR:  syntax error at or near "NUL"
LINE 5: id3 INTEGER NOT NUL, id4 INT4 UNIQUE NOT NULL, id5 TEXT UNIQ...
                        ^
-- long line to be truncated both ways, many lines
CREATE
TEMPORARY
TABLE
foo
(id
INT4
UNIQUE NOT NULL, idx INT4 UNIQUE NOT NULL, idy INT4 UNIQUE NOT NULL, id2 TEXT NOT NULL PRIMARY KEY, id3 INTEGER NOT NUL, id4 INT4 UNIQUE NOT NULL, id5 TEXT UNIQUE NOT NULL,
idz INT4 UNIQUE NOT NULL,
idv INT4 UNIQUE NOT NULL);
ERROR:  syntax error at or near "NUL"
LINE 7: ...L, id2 TEXT NOT NULL PRIMARY KEY, id3 INTEGER NOT NUL, id4 I...
                                                             ^
-- more than 10 lines...
CREATE
TEMPORARY
TABLE
foo
(id
INT4
UNIQUE
NOT
NULL
,
idm
INT4
UNIQUE
NOT
NULL,
idx INT4 UNIQUE NOT NULL, idy INT4 UNIQUE NOT NULL, id2 TEXT NOT NULL PRIMARY KEY, id3 INTEGER NOT NUL, id4 INT4 UNIQUE NOT NULL, id5 TEXT UNIQUE NOT NULL,
idz INT4 UNIQUE NOT NULL,
idv
INT4
UNIQUE
NOT
NULL);
ERROR:  syntax error at or near "NUL"
LINE 16: ...L, id2 TEXT NOT NULL PRIMARY KEY, id3 INTEGER NOT NUL, id4 I...
                                                              ^

```

## High-Level Overview

This file (`errors.out`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 448
- Total characters: 12740
- Identifiers found: 19

### Extracted Identifiers

The following 19 identifiers were extracted from this file:

- `314159`
- `VALUES`
- `disagreement`
- `drop`
- `foo`
- `function`
- `int2um`
- `list`
- `must`
- `name`
- `newavg2`
- `newcnt`
- `newcnt1`
- `nonesuch`
- `operator`
- `pg_class`
- `pg_database`
- `sets`
- `stud_emp`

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
