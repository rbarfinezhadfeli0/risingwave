# Documentation: cdc.validate.postgres.slt

## File Metadata
- **Path:** `e2e_test/source_legacy/cdc/cdc.validate.postgres.slt`
- **Type:** .slt
- **Size:** 7029 characters, 304 lines
- **Language:** SLT

## Original Source

```slt
# CDC Postgres source validate test
control substitution on

# invalid username
statement error
create table shipments (
  shipment_id INTEGER,
  order_id INTEGER,
  origin STRING,
  destination STRING,
  is_arrived boolean,
 PRIMARY KEY (shipment_id)
) with (
 connector = 'postgres-cdc',
 hostname = 'db',
 port = '5432',
 username = 'posres',
 password = 'postgres',
 database.name = 'cdc_test',
 table.name = 'shipments',
 slot.name = 'shipments'
);

# invalid not null
statement error CDC table with NOT NULL constraint is not supported
create table shipments (
  shipment_id INTEGER,
  order_id INTEGER,
  origin STRING,
  destination STRING NOT NULL,
  is_arrived boolean NOT NULL,
 PRIMARY KEY (shipment_id)
) with (
 connector = 'postgres-cdc',
 hostname = '${PGHOST:localhost}',
 port = '${PGPORT:5432}',
 username = '${PGUSER:$USER}',
 password = '${PGPASSWORD:}',
 database.name = '${PGDATABASE:postgres}',
 table.name = 'shipments',
 slot.name = 'shipments'
);

# invalid password
statement error
create table shipments (
  shipment_id INTEGER,
  order_id INTEGER,
  origin STRING,
  destination STRING,
  is_arrived boolean,
 PRIMARY KEY (shipment_id)
) with (
 connector = 'postgres-cdc',
 hostname = 'db',
 port = '5432',
 username = 'postgres',
 password = 'otgres',
 database.name = 'cdc_test',
 table.name = 'shipments',
 slot.name = 'shipments'
);

# invalid table name
statement error
create table shipments (
  shipment_id INTEGER,
  order_id INTEGER,
  origin STRING,
  destination STRING,
  is_arrived boolean,
 PRIMARY KEY (shipment_id)
) with (
 connector = 'postgres-cdc',
 hostname = 'db',
 port = '5432',
 username = 'postgres',
 password = 'postgres',
 database.name = 'cdc_test',
 table.name = 'shipment',
 slot.name = 'shipments'
);


# invalid primary key
statement error
create table shipments (
  shipment_id INTEGER,
  order_id INTEGER,
  origin STRING,
  destination STRING,
  is_arrived boolean,
 PRIMARY KEY (order_id)
) with (
 connector = 'postgres-cdc',
 hostname = 'db',
 port = '5432',
 username = 'postgres',
 password = 'postgres',
 database.name = 'cdc_test',
 schema.name = 'public',
 table.name = 'shipments',
 slot.name = 'shipments'
);


# column name mismatch
statement error
create table shipments (
  shipment_id INTEGER,
  orderid INTEGER,
  origin STRING,
  destination STRING,
  is_arrived boolean,
 PRIMARY KEY (shipment_id)
) with (
 connector = 'postgres-cdc',
 hostname = 'db',
 port = '5432',
 username = 'postgres',
 password = 'postgres',
 database.name = 'cdc_test',
 schema.name = 'public',
 table.name = 'shipments',
 slot.name = 'shipments'
);

# column data type mismatch
statement error
create table shipments (
  shipment_id INTEGER,
  order_id real,
  origin STRING,
  destination STRING,
  is_arrived boolean,
 PRIMARY KEY (shipment_id)
) with (
 connector = 'postgres-cdc',
 hostname = 'db',
 port = '5432',
 username = 'postgres',
 password = 'postgres',
 database.name = 'cdc_test',
 schema.name = 'public',
 table.name = 'shipments',
 slot.name = 'shipments'
);

# format & encode provided and match with debezium json, this is okay
statement ok
explain create table shipments (
  shipment_id INTEGER,
  order_id INTEGER,
  origin STRING,
  destination STRING,
  is_arrived boolean,
 PRIMARY KEY (shipment_id)
) with (
 connector = 'postgres-cdc',
 hostname = 'db',
 port = '5432',
 username = 'postgres',
 password = 'postgres',
 database.name = 'cdc_test',
 schema.name = 'public',
 table.name = 'shipments',
 slot.name = 'shipments'
) format debezium encode json;

# format & encode provided but mismatch with debezium json, this is not allowed
statement error Row format for CDC connectors should be either omitted or set to `FORMAT DEBEZIUM ENCODE JSON`
create table shipments (
  shipment_id INTEGER,
  order_id real,
  origin STRING,
  destination STRING,
  is_arrived boolean,
 PRIMARY KEY (shipment_id)
) with (
 connector = 'postgres-cdc',
 hostname = 'db',
 port = '5432',
 username = 'postgres',
 password = 'postgres',
 database.name = 'cdc_test',
 schema.name = 'public',
 table.name = 'shipments',
 slot.name = 'shipments'
) format canal encode csv;

statement error Not supported: Non-generated column found after a generated column.
create table shipments (
  next_shipment_id INTEGER as shipment + 1,
  shipment_id INTEGER,
  order_id INTEGER,
  origin STRING,
  destination STRING,
  is_arrived boolean,
 PRIMARY KEY (shipment_id)
) with (
 connector = 'postgres-cdc',
 hostname = '${PGHOST:localhost}',
 port = '${PGPORT:5432}',
 username = '${PGUSER:$USER}',
 password = '${PGPASSWORD:}',
 database.name = '${PGDATABASE:postgres}',
 table.name = 'shipments',
 slot.name = 'shipments'
);

statement ok
explain create table numeric_to_rw_int256 (
  id int,
  num rw_int256,
  PRIMARY KEY (id)
) with (
 connector = 'postgres-cdc',
 hostname = 'db',
 port = '5432',
 username = '${PGUSER:$USER}',
 password = '${PGPASSWORD:}',
 database.name = 'cdc_test',
 schema.name = 'public',
 table.name = 'numeric_table',
 slot.name = 'numeric_to_rw_int256'
);

statement ok
explain create table numeric_to_varchar (
  id int,
  num varchar,
  PRIMARY KEY (id)
) with (
 connector = 'postgres-cdc',
 hostname = 'db',
 port = '5432',
 username = '${PGUSER:$USER}',
 password = '${PGPASSWORD:}',
 database.name = 'cdc_test',
 schema.name = 'public',
 table.name = 'numeric_table',
 slot.name = 'numeric_to_varchar'
);

statement ok
explain create table enum_to_varchar (
  id int,
  current_mood varchar,
  PRIMARY KEY (id)
) with (
 connector = 'postgres-cdc',
 hostname = '${PGHOST:localhost}',
 port = '${PGPORT:5432}',
 username = '${PGUSER:$USER}',
 password = '${PGPASSWORD:}',
 database.name = '${PGDATABASE:postgres}',
 table.name = 'enum_table',
 slot.name = 'enum_to_varchar'
);

# generated column
statement ok
create table shipments (
  shipment_id INTEGER,
  order_id INTEGER,
  origin STRING,
  destination STRING,
  is_arrived boolean,
  generated_c INTEGER AS shipment_id + order_id,
 PRIMARY KEY (shipment_id)
) with (
 connector = 'postgres-cdc',
 hostname = '${PGHOST:localhost}',
 port = '${PGPORT:5432}',
 username = '${PGUSER:$USER}',
 password = '${PGPASSWORD:}',
 database.name = '${PGDATABASE:postgres}',
 schema.name = 'public',
 table.name = 'shipments',
 slot.name = 'shipments'
);

statement ok
drop table shipments;

statement error Table 'partitioned_timestamp_table' has partitions, which requires publication 'rw_publication_pubviaroot_false' to be created with `publish_via_partition_root = true`.
CREATE TABLE IF NOT EXISTS partitioned_timestamp_table(
  c_int int,
  c_boolean boolean,
  c_timestamp timestamp,
  PRIMARY KEY (c_int, c_timestamp)
) WITH (
 connector = 'postgres-cdc',
 hostname = '${PGHOST:localhost}',
 port = '${PGPORT:5432}',
 username = '${PGUSER:$USER}',
 password = '${PGPASSWORD:}',
 database.name = '${PGDATABASE:postgres}',
 schema.name = 'public',
 table.name = 'partitioned_timestamp_table',
 publication.name = 'rw_publication_pubviaroot_false',
 slot.name = 'my_slot_partition'
);

```

## High-Level Overview

This file (`cdc.validate.postgres.slt`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 304
- Total characters: 7029
- Identifiers found: 24

### Extracted Identifiers

The following 24 identifiers were extracted from this file:

- `KEY`
- `WITH`
- `c_boolean`
- `c_int`
- `c_timestamp`
- `cdc_test`
- `current_mood`
- `enum_table`
- `enum_to_varchar`
- `generated_c`
- `is_arrived`
- `mismatch`
- `my_slot_partition`
- `next_shipment_id`
- `numeric_table`
- `numeric_to_rw_int256`
- `numeric_to_varchar`
- `order_id`
- `partitioned_timestamp_table`
- `publish_via_partition_root`
- `rw_publication_pubviaroot_false`
- `shipment_id`
- `shipments`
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
