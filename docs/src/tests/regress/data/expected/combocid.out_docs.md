# Documentation: combocid.out

## File Metadata
- **Path:** `src/tests/regress/data/expected/combocid.out`
- **Type:** .out
- **Size:** 4314 characters, 170 lines
- **Language:** OUT

## Original Source

```out
--
-- Tests for some likely failure cases with combo cmin/cmax mechanism
--
CREATE TEMP TABLE combocidtest (foobar int);
BEGIN;
-- a few dummy ops to push up the CommandId counter
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest VALUES (1);
INSERT INTO combocidtest VALUES (2);
SELECT ctid,cmin,* FROM combocidtest;
 ctid  | cmin | foobar 
-------+------+--------
 (0,1) |   10 |      1
 (0,2) |   11 |      2
(2 rows)

SAVEPOINT s1;
UPDATE combocidtest SET foobar = foobar + 10;
-- here we should see only updated tuples
SELECT ctid,cmin,* FROM combocidtest;
 ctid  | cmin | foobar 
-------+------+--------
 (0,3) |   12 |     11
 (0,4) |   12 |     12
(2 rows)

ROLLBACK TO s1;
-- now we should see old tuples, but with combo CIDs starting at 0
SELECT ctid,cmin,* FROM combocidtest;
 ctid  | cmin | foobar 
-------+------+--------
 (0,1) |    0 |      1
 (0,2) |    1 |      2
(2 rows)

COMMIT;
-- combo data is not there anymore, but should still see tuples
SELECT ctid,cmin,* FROM combocidtest;
 ctid  | cmin | foobar 
-------+------+--------
 (0,1) |    0 |      1
 (0,2) |    1 |      2
(2 rows)

-- Test combo CIDs with portals
BEGIN;
INSERT INTO combocidtest VALUES (333);
DECLARE c CURSOR FOR SELECT ctid,cmin,* FROM combocidtest;
DELETE FROM combocidtest;
FETCH ALL FROM c;
 ctid  | cmin | foobar 
-------+------+--------
 (0,1) |    1 |      1
 (0,2) |    1 |      2
 (0,5) |    0 |    333
(3 rows)

ROLLBACK;
SELECT ctid,cmin,* FROM combocidtest;
 ctid  | cmin | foobar 
-------+------+--------
 (0,1) |    1 |      1
 (0,2) |    1 |      2
(2 rows)

-- check behavior with locked tuples
BEGIN;
-- a few dummy ops to push up the CommandId counter
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest SELECT 1 LIMIT 0;
INSERT INTO combocidtest VALUES (444);
SELECT ctid,cmin,* FROM combocidtest;
 ctid  | cmin | foobar 
-------+------+--------
 (0,1) |    1 |      1
 (0,2) |    1 |      2
 (0,6) |   10 |    444
(3 rows)

SAVEPOINT s1;
-- this doesn't affect cmin
SELECT ctid,cmin,* FROM combocidtest FOR UPDATE;
 ctid  | cmin | foobar 
-------+------+--------
 (0,1) |    1 |      1
 (0,2) |    1 |      2
 (0,6) |   10 |    444
(3 rows)

SELECT ctid,cmin,* FROM combocidtest;
 ctid  | cmin | foobar 
-------+------+--------
 (0,1) |    1 |      1
 (0,2) |    1 |      2
 (0,6) |   10 |    444
(3 rows)

-- but this does
UPDATE combocidtest SET foobar = foobar + 10;
SELECT ctid,cmin,* FROM combocidtest;
 ctid  | cmin | foobar 
-------+------+--------
 (0,7) |   12 |     11
 (0,8) |   12 |     12
 (0,9) |   12 |    454
(3 rows)

ROLLBACK TO s1;
SELECT ctid,cmin,* FROM combocidtest;
 ctid  | cmin | foobar 
-------+------+--------
 (0,1) |   12 |      1
 (0,2) |   12 |      2
 (0,6) |    0 |    444
(3 rows)

COMMIT;
SELECT ctid,cmin,* FROM combocidtest;
 ctid  | cmin | foobar 
-------+------+--------
 (0,1) |   12 |      1
 (0,2) |   12 |      2
 (0,6) |    0 |    444
(3 rows)

-- test for bug reported in
-- CABRT9RC81YUf1=jsmWopcKJEro=VoeG2ou6sPwyOUTx_qteRsg@mail.gmail.com
CREATE TABLE IF NOT EXISTS testcase(
	id int PRIMARY KEY,
	balance numeric
);
INSERT INTO testcase VALUES (1, 0);
BEGIN;
SELECT * FROM testcase WHERE testcase.id = 1 FOR UPDATE;
 id | balance 
----+---------
  1 |       0
(1 row)

UPDATE testcase SET balance = balance + 400 WHERE id=1;
SAVEPOINT subxact;
UPDATE testcase SET balance = balance - 100 WHERE id=1;
ROLLBACK TO SAVEPOINT subxact;
-- should return one tuple
SELECT * FROM testcase WHERE id = 1 FOR UPDATE;
 id | balance 
----+---------
  1 |     400
(1 row)

ROLLBACK;
DROP TABLE testcase;

```

## High-Level Overview

This file (`combocid.out`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 170
- Total characters: 4314
- Identifiers found: 8

### Extracted Identifiers

The following 8 identifiers were extracted from this file:

- `333`
- `400`
- `444`
- `454`
- `CommandId`
- `VALUES`
- `combocidtest`
- `testcase`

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
