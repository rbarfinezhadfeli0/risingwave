# Documentation: macaddr.out

## File Metadata
- **Path:** `src/tests/regress/data/expected/macaddr.out`
- **Type:** .out
- **Size:** 4271 characters, 161 lines
- **Language:** OUT

## Original Source

```out
--
-- macaddr
--
CREATE TABLE macaddr_data (a int, b macaddr);
INSERT INTO macaddr_data VALUES (1, '08:00:2b:01:02:03');
INSERT INTO macaddr_data VALUES (2, '08-00-2b-01-02-03');
INSERT INTO macaddr_data VALUES (3, '08002b:010203');
INSERT INTO macaddr_data VALUES (4, '08002b-010203');
INSERT INTO macaddr_data VALUES (5, '0800.2b01.0203');
INSERT INTO macaddr_data VALUES (6, '0800-2b01-0203');
INSERT INTO macaddr_data VALUES (7, '08002b010203');
INSERT INTO macaddr_data VALUES (8, '0800:2b01:0203'); -- invalid
ERROR:  invalid input syntax for type macaddr: "0800:2b01:0203"
LINE 1: INSERT INTO macaddr_data VALUES (8, '0800:2b01:0203');
                                            ^
INSERT INTO macaddr_data VALUES (9, 'not even close'); -- invalid
ERROR:  invalid input syntax for type macaddr: "not even close"
LINE 1: INSERT INTO macaddr_data VALUES (9, 'not even close');
                                            ^
INSERT INTO macaddr_data VALUES (10, '08:00:2b:01:02:04');
INSERT INTO macaddr_data VALUES (11, '08:00:2b:01:02:02');
INSERT INTO macaddr_data VALUES (12, '08:00:2a:01:02:03');
INSERT INTO macaddr_data VALUES (13, '08:00:2c:01:02:03');
INSERT INTO macaddr_data VALUES (14, '08:00:2a:01:02:04');
SELECT * FROM macaddr_data;
 a  |         b         
----+-------------------
  1 | 08:00:2b:01:02:03
  2 | 08:00:2b:01:02:03
  3 | 08:00:2b:01:02:03
  4 | 08:00:2b:01:02:03
  5 | 08:00:2b:01:02:03
  6 | 08:00:2b:01:02:03
  7 | 08:00:2b:01:02:03
 10 | 08:00:2b:01:02:04
 11 | 08:00:2b:01:02:02
 12 | 08:00:2a:01:02:03
 13 | 08:00:2c:01:02:03
 14 | 08:00:2a:01:02:04
(12 rows)

CREATE INDEX macaddr_data_btree ON macaddr_data USING btree (b);
CREATE INDEX macaddr_data_hash ON macaddr_data USING hash (b);
SELECT a, b, trunc(b) FROM macaddr_data ORDER BY 2, 1;
 a  |         b         |       trunc       
----+-------------------+-------------------
 12 | 08:00:2a:01:02:03 | 08:00:2a:00:00:00
 14 | 08:00:2a:01:02:04 | 08:00:2a:00:00:00
 11 | 08:00:2b:01:02:02 | 08:00:2b:00:00:00
  1 | 08:00:2b:01:02:03 | 08:00:2b:00:00:00
  2 | 08:00:2b:01:02:03 | 08:00:2b:00:00:00
  3 | 08:00:2b:01:02:03 | 08:00:2b:00:00:00
  4 | 08:00:2b:01:02:03 | 08:00:2b:00:00:00
  5 | 08:00:2b:01:02:03 | 08:00:2b:00:00:00
  6 | 08:00:2b:01:02:03 | 08:00:2b:00:00:00
  7 | 08:00:2b:01:02:03 | 08:00:2b:00:00:00
 10 | 08:00:2b:01:02:04 | 08:00:2b:00:00:00
 13 | 08:00:2c:01:02:03 | 08:00:2c:00:00:00
(12 rows)

SELECT b <  '08:00:2b:01:02:04' FROM macaddr_data WHERE a = 1; -- true
 ?column? 
----------
 t
(1 row)

SELECT b >  '08:00:2b:01:02:04' FROM macaddr_data WHERE a = 1; -- false
 ?column? 
----------
 f
(1 row)

SELECT b >  '08:00:2b:01:02:03' FROM macaddr_data WHERE a = 1; -- false
 ?column? 
----------
 f
(1 row)

SELECT b <= '08:00:2b:01:02:04' FROM macaddr_data WHERE a = 1; -- true
 ?column? 
----------
 t
(1 row)

SELECT b >= '08:00:2b:01:02:04' FROM macaddr_data WHERE a = 1; -- false
 ?column? 
----------
 f
(1 row)

SELECT b =  '08:00:2b:01:02:03' FROM macaddr_data WHERE a = 1; -- true
 ?column? 
----------
 t
(1 row)

SELECT b <> '08:00:2b:01:02:04' FROM macaddr_data WHERE a = 1; -- true
 ?column? 
----------
 t
(1 row)

SELECT b <> '08:00:2b:01:02:03' FROM macaddr_data WHERE a = 1; -- false
 ?column? 
----------
 f
(1 row)

SELECT ~b                       FROM macaddr_data;
     ?column?      
-------------------
 f7:ff:d4:fe:fd:fc
 f7:ff:d4:fe:fd:fc
 f7:ff:d4:fe:fd:fc
 f7:ff:d4:fe:fd:fc
 f7:ff:d4:fe:fd:fc
 f7:ff:d4:fe:fd:fc
 f7:ff:d4:fe:fd:fc
 f7:ff:d4:fe:fd:fb
 f7:ff:d4:fe:fd:fd
 f7:ff:d5:fe:fd:fc
 f7:ff:d3:fe:fd:fc
 f7:ff:d5:fe:fd:fb
(12 rows)

SELECT  b & '00:00:00:ff:ff:ff' FROM macaddr_data;
     ?column?      
-------------------
 00:00:00:01:02:03
 00:00:00:01:02:03
 00:00:00:01:02:03
 00:00:00:01:02:03
 00:00:00:01:02:03
 00:00:00:01:02:03
 00:00:00:01:02:03
 00:00:00:01:02:04
 00:00:00:01:02:02
 00:00:00:01:02:03
 00:00:00:01:02:03
 00:00:00:01:02:04
(12 rows)

SELECT  b | '01:02:03:04:05:06' FROM macaddr_data;
     ?column?      
-------------------
 09:02:2b:05:07:07
 09:02:2b:05:07:07
 09:02:2b:05:07:07
 09:02:2b:05:07:07
 09:02:2b:05:07:07
 09:02:2b:05:07:07
 09:02:2b:05:07:07
 09:02:2b:05:07:06
 09:02:2b:05:07:06
 09:02:2b:05:07:07
 09:02:2f:05:07:07
 09:02:2b:05:07:06
(12 rows)

DROP TABLE macaddr_data;

```

## High-Level Overview

This file (`macaddr.out`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 161
- Total characters: 4271
- Identifiers found: 8

### Extracted Identifiers

The following 8 identifiers were extracted from this file:

- `VALUES`
- `btree`
- `hash`
- `macaddr`
- `macaddr_data`
- `macaddr_data_btree`
- `macaddr_data_hash`
- `trunc`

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
