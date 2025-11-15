# Documentation: not_null.slt

## File Metadata
- **Path:** `e2e_test/ddl/not_null.slt`
- **Type:** .slt
- **Size:** 5110 characters, 183 lines
- **Language:** SLT

## Original Source

```slt
### Test batch input

statement ok
CREATE TABLE test_struct (
  id INT PRIMARY KEY,
  info STRUCT <first_name VARCHAR, last_name VARCHAR> NOT NULL
);

statement error alter table add NOT NULL columns must have default value
ALTER TABLE test_struct ADD newcolumn FLOAT NOT NULL;

statement ok
INSERT INTO test_struct (id, info) VALUES (1, ('Alice', 'Smith'));

statement error null value in column "info" of relation "test_struct" violates not-null constraint
INSERT INTO test_struct (id, info) VALUES (2, NULL);

statement ok
FLUSH;

statement error null value in column "info" of relation "test_struct" violates not-null constraint
UPDATE test_struct SET info = NULL WHERE id = 1;

statement ok
INSERT INTO test_struct (id, info)
SELECT 3, ROW('John', 'Doe')::STRUCT <first_name VARCHAR, last_name VARCHAR>;

statement error null value in column "info" of relation "test_struct" violates not-null constraint
INSERT INTO test_struct (id, info)
SELECT 4,  NULL::STRUCT <first_name VARCHAR, last_name VARCHAR>;

statement ok
UPDATE test_struct SET info = (SELECT ROW('Jane', 'Smith')::STRUCT <first_name VARCHAR, last_name VARCHAR>) WHERE id = 1;

statement error null value in column "info" of relation "test_struct" violates not-null constraint
UPDATE test_struct SET info = (SELECT NULL::STRUCT <first_name VARCHAR, last_name VARCHAR>) WHERE id = 1;

statement ok
FLUSH;

query TT
SELECT COUNT(*) FROM test_struct;
----
2

statement ok
DROP TABLE test_struct;

statement ok
CREATE TABLE test_array (
  id INT PRIMARY KEY,
  numbers INT[] NOT NULL
);

statement ok
INSERT INTO test_array (id, numbers) VALUES (1, ARRAY[1, 2, 3]);

statement error null value in column "numbers" of relation "test_array" violates not-null constraint
INSERT INTO test_array (id, numbers) VALUES (2, NULL);

statement ok
FLUSH;

statement error null value in column "numbers" of relation "test_array" violates not-null constraint
UPDATE test_array SET numbers = NULL WHERE id = 1;

statement ok
UPDATE test_array SET numbers = ARRAY[]::INT[] WHERE id = 1;

statement ok
INSERT INTO test_array (id, numbers)
SELECT 3, ARRAY[4, 5, 6];

statement error null value in column "numbers" of relation "test_array" violates not-null constraint
INSERT INTO test_array (id, numbers)
SELECT 4, NULL::INT[];

statement ok
UPDATE test_array SET numbers = (SELECT ARRAY[7,8,9]) WHERE id = 1;

statement error null value in column "numbers" of relation "test_array" violates not-null constraint
UPDATE test_array SET numbers = (SELECT NULL::INT[]) WHERE id = 1;

statement ok
FLUSH;

query TT
SELECT COUNT(*) FROM test_array;
----
2

statement ok
DROP TABLE test_array;

### Test stream input

statement error Invalid input syntax: NOT NULL constraint is not supported in source schema
CREATE SOURCE invalid_source (
  column1 varchar NOT NULL
) with (
  connector = 'kafka',
  topic = 'source',
  properties.bootstrap.server = 'localhost:29092'
) FORMAT PLAIN ENCODE JSON;

statement ok
CREATE TABLE test_person (id INT PRIMARY KEY NOT NULL, name VARCHAR NULL, age INT NOT NULL, height FLOAT NOT NULL);

query TT
select column_name, is_nullable from information_schema.columns where table_name = 'test_person' order by column_name;
----
age    NO
height NO
id     NO
name   YES

query TT
select rw_catalog.rw_columns.name, is_nullable from rw_catalog.rw_columns JOIN rw_catalog.rw_tables ON rw_catalog.rw_columns.relation_id = w_catalog.rw_tables.id WHERE rw_catalog.rw_tables.name = 'test_person' order by rw_catalog.rw_columns.name;
----
_rw_timestamp t
age           f
height        f
id            f
name          t

statement ok
INSERT INTO test_person (id, name, age, height) VALUES (1, 'Alice', 30, 5.5);

statement ok
INSERT INTO test_person (id, name, age, height) VALUES (2, NULL, 25, 6.0);

statement error null value in column "id" of relation "test_person" violates not-null constraint
INSERT INTO test_person (id, name, age, height) VALUES (NULL, 'Bob', 40, 5.8);

statement error null value in column "age" of relation "test_person" violates not-null constraint
INSERT INTO test_person (id, name, age, height) VALUES (3, 'Charlie', NULL, 6.1);

statement error null value in column "height" of relation "test_person" violates not-null constraint
INSERT INTO test_person (id, name, age, height) VALUES (4, 'Diana', 35, NULL);

statement ok
FLUSH;

query TT
SELECT COUNT(*) FROM test_person;
----
2

statement ok
CREATE TABLE test_person_source (id INT PRIMARY KEY, name VARCHAR NULL, age INT, height FLOAT);

statement ok
INSERT INTO test_person_source (id, name, age, height) VALUES
  (101, 'John', 28, 5.9),
  (102, 'Sarah', NULL, 5.5),
  (103, NULL, 40, 6.1),
  (104, 'Michael', 35, NULL),
  (105, 'Emma', 29, 5.4);

statement ok
CREATE SINK test_person_sink INTO test_person AS SELECT * FROM test_person_source;

statement ok
FLUSH;

query TT
SELECT * FROM test_person ORDER BY id;
----
  1 Alice    30    5.5
  2 NULL     25      6
101 John     28    5.9
103 NULL     40    6.1
105 Emma     29    5.4

statement ok
DROP SINK test_person_sink;

statement ok
DROP TABLE test_person_source;

statement ok
DROP TABLE test_person;

```

## High-Level Overview

This file (`not_null.slt`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 183
- Total characters: 5110
- Identifiers found: 21

### Extracted Identifiers

The following 21 identifiers were extracted from this file:

- `COUNT`
- `ROW`
- `VALUES`
- `column_name`
- `first_name`
- `information_schema`
- `invalid_source`
- `is_nullable`
- `last_name`
- `relation_id`
- `rw_catalog`
- `rw_columns`
- `rw_tables`
- `table_name`
- `test_array`
- `test_person`
- `test_person_sink`
- `test_person_source`
- `test_struct`
- `w_catalog`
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
