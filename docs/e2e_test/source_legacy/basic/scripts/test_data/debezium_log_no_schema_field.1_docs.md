# Documentation: debezium_log_no_schema_field.1

## File Metadata
- **Path:** `e2e_test/source_legacy/basic/scripts/test_data/debezium_log_no_schema_field.1`
- **Type:** .1
- **Size:** 4352 characters, 11 lines
- **Language:** 1

## Original Source

```1
{"before":null,"after":{"id":1001,"first_name":"Sally","last_name":"Thomas","email":"sally.thomas@acme.com"},"source":{"version":"1.9.5.Final","connector":"mysql","name":"dbserver1","ts_ms":1661327688868,"snapshot":"true","db":"inventory","sequence":null,"table":"customers","server_id":0,"gtid":null,"file":"mysql-bin.000003","pos":157,"row":0,"thread":null,"query":null},"op":"r","ts_ms":1661327688868,"transaction":null}
{"before":null,"after":{"id":1002,"first_name":"George","last_name":"Bailey","email":"gbailey@foobar.com"},"source":{"version":"1.9.5.Final","connector":"mysql","name":"dbserver1","ts_ms":1661327688868,"snapshot":"true","db":"inventory","sequence":null,"table":"customers","server_id":0,"gtid":null,"file":"mysql-bin.000003","pos":157,"row":0,"thread":null,"query":null},"op":"r","ts_ms":1661327688869,"transaction":null}
{"before":null,"after":{"id":1003,"first_name":"Edward","last_name":"Walker","email":"ed@walker.com"},"source":{"version":"1.9.5.Final","connector":"mysql","name":"dbserver1","ts_ms":1661327688869,"snapshot":"true","db":"inventory","sequence":null,"table":"customers","server_id":0,"gtid":null,"file":"mysql-bin.000003","pos":157,"row":0,"thread":null,"query":null},"op":"r","ts_ms":1661327688869,"transaction":null}
{"before":null,"after":{"id":1004,"first_name":"Anne","last_name":"Kretchmar","email":"annek@noanswer.org"},"source":{"version":"1.9.5.Final","connector":"mysql","name":"dbserver1","ts_ms":1661327688869,"snapshot":"true","db":"inventory","sequence":null,"table":"customers","server_id":0,"gtid":null,"file":"mysql-bin.000003","pos":157,"row":0,"thread":null,"query":null},"op":"r","ts_ms":1661327688869,"transaction":null}
{"before":null,"after":{"id":1005,"first_name":"add","last_name":"add","email":"add"},"source":{"version":"1.9.5.Final","connector":"mysql","name":"dbserver1","ts_ms":1661328018000,"snapshot":"false","db":"inventory","sequence":null,"table":"customers","server_id":223344,"gtid":null,"file":"mysql-bin.000003","pos":392,"row":0,"thread":12,"query":null},"op":"c","ts_ms":1661328018647,"transaction":null}
{"before":{"id":1004,"first_name":"Anne","last_name":"Kretchmar","email":"annek@noanswer.org"},"after":{"id":1004,"first_name":"Anne1","last_name":"Kretchmar","email":"annek@noanswer.org"},"source":{"version":"1.9.5.Final","connector":"mysql","name":"dbserver1","ts_ms":1661328309000,"snapshot":"false","db":"inventory","sequence":null,"table":"customers","server_id":223344,"gtid":null,"file":"mysql-bin.000003","pos":722,"row":0,"thread":12,"query":null},"op":"u","ts_ms":1661328309259,"transaction":null}
{"before":null,"after":{"id":1006,"first_name":"add1","last_name":"add1","email":"add1"},"source":{"version":"1.9.5.Final","connector":"mysql","name":"dbserver1","ts_ms":1661328391000,"snapshot":"false","db":"inventory","sequence":null,"table":"customers","server_id":223344,"gtid":null,"file":"mysql-bin.000003","pos":1109,"row":0,"thread":12,"query":null},"op":"c","ts_ms":1661328391047,"transaction":null}
{"before":{"id":1005,"first_name":"add","last_name":"add","email":"add"},"after":{"id":1005,"first_name":"add","last_name":"add2","email":"add"},"source":{"version":"1.9.5.Final","connector":"mysql","name":"dbserver1","ts_ms":1661328502000,"snapshot":"false","db":"inventory","sequence":null,"table":"customers","server_id":223344,"gtid":null,"file":"mysql-bin.000003","pos":1442,"row":0,"thread":12,"query":null},"op":"u","ts_ms":1661328502928,"transaction":null}
{"before":{"id":1006,"first_name":"add1","last_name":"add1","email":"add1"},"after":{"id":1006,"first_name":"add1","last_name":"add2","email":"add1"},"source":{"version":"1.9.5.Final","connector":"mysql","name":"dbserver1","ts_ms":1661328502000,"snapshot":"false","db":"inventory","sequence":null,"table":"customers","server_id":223344,"gtid":null,"file":"mysql-bin.000003","pos":1442,"row":1,"thread":12,"query":null},"op":"u","ts_ms":1661328502928,"transaction":null}
{"before":{"id":1006,"first_name":"add1","last_name":"add2","email":"add1"},"after":null,"source":{"version":"1.9.5.Final","connector":"mysql","name":"dbserver1","ts_ms":1661328550000,"snapshot":"false","db":"inventory","sequence":null,"table":"customers","server_id":223344,"gtid":null,"file":"mysql-bin.000003","pos":1831,"row":0,"thread":12,"query":null},"op":"d","ts_ms":1661328550620,"transaction":null}

```

## High-Level Overview

This file (`debezium_log_no_schema_field.1`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 11
- Total characters: 4352
- Identifiers found: 4

### Extracted Identifiers

The following 4 identifiers were extracted from this file:

- `first_name`
- `last_name`
- `server_id`
- `ts_ms`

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
