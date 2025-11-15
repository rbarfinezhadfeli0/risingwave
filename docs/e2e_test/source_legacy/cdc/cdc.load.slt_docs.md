# Documentation: cdc.load.slt

## File Metadata
- **Path:** `e2e_test/source_legacy/cdc/cdc.load.slt`
- **Type:** .slt
- **Size:** 9472 characters, 381 lines
- **Language:** SLT

## Original Source

```slt
# CDC source basic test
control substitution on

statement ok
create table products ( id INT,
 name STRING,
 description STRING,
 PRIMARY KEY (id)
) with (
 connector = 'mysql-cdc',
 hostname = 'mysql',
 port = '3306',
 username = 'dbz',
 password = '123456',
 database.name = 'my@db',
 table.name = 'products',
 server.id = '5085'
);

statement ok
create materialized view products_cnt as select count(*) as cnt from products;

statement ok
create table orders (
   order_id int,
   order_date timestamp,
   customer_name string,
   price decimal,
   product_id int,
   order_status smallint,
   PRIMARY KEY (order_id)
) with (
 connector = 'mysql-cdc',
 hostname = 'mysql',
 port = '3306',
 username = 'dbz',
 password = '123456',
 database.name = 'my@db',
 table.name = 'orders',
 server.id = '5086'
);

statement ok
create materialized view orders_cnt as select count(*) as cnt from orders;

statement ok
create table shipments (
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
create materialized view shipments_cnt as select count(*) as cnt from shipments;

# Create a mview upon above three tables
statement ok
create materialized view enriched_orders as SELECT o.*, p.name, p.description, s.shipment_id, s.origin, s.destination, s.is_arrived
 FROM orders AS o
 LEFT JOIN products AS p ON o.product_id = p.id
 LEFT JOIN shipments AS s ON o.order_id = s.order_id;

statement ok
create table mytable (
  v1 INTEGER,
  v2 INTEGER,
  v3 STRING,
 PRIMARY KEY (v1)
) with (
 connector = 'mysql-cdc',
 hostname = 'mysql',
 port = '3306',
 username = 'root',
 password = '123456',
 database.name = 'my@db',
 table.name = 'mytable',
 server.id = '5087'
);

# Some columns missing and reordered (mysql-cdc)
statement ok
create table orders_2 (
   order_id int,
   price decimal,
   customer_name string,
   PRIMARY KEY (order_id)
) with (
 connector = 'mysql-cdc',
 hostname = 'mysql',
 port = '3306',
 username = 'root',
 password = '123456',
 database.name = 'my@db',
 table.name = 'orders',
 server.id = '5088'
);

statement error
create table tt3_rw (
   v1 int,
   v2 timestamp,
   PRIMARY KEY (v1)
) with (
 connector = 'mysql-cdc',
 hostname = 'mysql',
 port = '3306',
 username = 'root',
 password = '123456',
 database.name = 'my@db',
 table.name = 'tt3',
 server.id = '5089'
);

statement ok
create table tt3_rw (
   v1 int,
   v2 timestamptz,
   PRIMARY KEY (v1)
) with (
 connector = 'mysql-cdc',
 hostname = 'mysql',
 port = '3306',
 username = 'root',
 password = '123456',
 database.name = 'my@db',
 table.name = 'tt3',
 server.id = '5089'
);

# Some columns missing and reordered (postgres-cdc)
statement ok
create table shipments_2 (
  origin STRING,
  destination STRING,
  shipment_id INTEGER,
  order_id INTEGER,
 PRIMARY KEY (shipment_id)
) with (
 connector = 'postgres-cdc',
 hostname = '${PGHOST:localhost}',
 port = '${PGPORT:5432}',
 username = '${PGUSER:$USER}',
 password = '${PGPASSWORD:}',
 database.name = '${PGDATABASE:postgres}',
 table.name = 'shipments'
);


# Test user-provided publication
statement ok
create table t1_rw (
    "V1" int primary key,
    v3 varchar
) with (
  connector = 'postgres-cdc',
  hostname = '${PGHOST:localhost}',
  port = '${PGPORT:5432}',
  username = '${PGUSER:$USER}',
  password = '${PGPASSWORD:}',
  database.name = '${PGDATABASE:postgres}',
  table.name='t1',
  schema.name='abs',
  slot.name='t1_slot',
  publication.name='my_publicaton',
  publication.create.enable='false'
);

statement error
create table person_rw (
    id int primary key,
    name varchar,
    email_address varchar
) with (
  connector = 'postgres-cdc',
  hostname = '${PGHOST:localhost}',
  port = '${PGPORT:5432}',
  username = '${PGUSER:$USER}',
  password = '${PGPASSWORD:}',
  database.name = '${PGDATABASE:postgres}',
  table.name='person',
  publication.name='dumb_publicaton',
  publication.create.enable='false'
);

statement ok
create table numeric_to_rw_int256 (
  id int,
  num rw_int256,
  PRIMARY KEY (id)
) with (
 connector = 'postgres-cdc',
 hostname = '${PGHOST:localhost}',
 port = '${PGPORT:5432}',
 username = '${PGUSER:$USER}',
 password = '${PGPASSWORD:}',
 database.name = '${PGDATABASE:postgres}',
 table.name = 'numeric_table',
 slot.name = 'numeric_to_rw_int256'
);

statement ok
create table numeric_to_varchar (
  id int,
  num varchar,
  PRIMARY KEY (id)
) with (
 connector = 'postgres-cdc',
 hostname = '${PGHOST:localhost}',
 port = '${PGPORT:5432}',
 username = '${PGUSER:$USER}',
 password = '${PGPASSWORD:}',
 database.name = '${PGDATABASE:postgres}',
 schema.name = 'public',
 table.name = 'numeric_table',
 slot.name = 'numeric_to_varchar'
);

statement ok
create table enum_to_varchar (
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

statement ok
create table upper_orders (
  id int,
  name varchar,
  PRIMARY KEY (id)
) with (
 connector = 'postgres-cdc',
 hostname = '${PGHOST:localhost}',
 port = '${PGPORT:5432}',
 username = '${PGUSER:$USER}',
 password = '${PGPASSWORD:}',
 database.name = '${PGDATABASE:postgres}',
 table.name = 'Orders',
 slot.name = 'orders'
);

statement ok
CREATE TABLE IF NOT EXISTS partitioned_timestamp_table_2023(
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
 table.name = 'partitioned_timestamp_table_2023',
 publication.name = 'rw_publication_partition_2023',
 slot.name = 'my_slot_partition'
);

statement error The ancestor or descendant partition 'partitioned_timestamp_table_2023' of the table partition 'partitioned_timestamp_table' is already covered in the publication 'rw_publication_partition_2023'.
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
 publication.name = 'rw_publication_partition_2023',
 slot.name = 'my_slot_partition'
);

statement error The ancestor or descendant partition 'partitioned_timestamp_table_2023' of the table partition 'partitioned_timestamp_table_2023_h1' is already covered in the publication 'rw_publication_partition_2023'.
CREATE TABLE IF NOT EXISTS partitioned_timestamp_table_2023_h1(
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
 table.name = 'partitioned_timestamp_table_2023_h1',
 publication.name = 'rw_publication_partition_2023',
 slot.name = 'my_slot_partition'
);

statement ok
DROP TABLE partitioned_timestamp_table_2023;

# for the partitioned table
statement ok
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
 publication.name = 'rw_publication_partition_root',
 slot.name = 'my_slot_partition'
);

# for only one partition, as Postgres does not support adding both a partitioned tableand its individual partitions to the same publication, we use different publication for the partition
statement ok
CREATE TABLE IF NOT EXISTS partitioned_timestamp_table_2023(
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
 table.name = 'partitioned_timestamp_table_2023',
 publication.name = 'rw_publication_partition',
 slot.name = 'my_slot_partition_2'
);

statement ok
CREATE TABLE json_table (
    id INT,
    c_json JSONB,
    c_jsonb JSONB,
    c_json_array JSONB[],
    c_jsonb_array JSONB[],
    PRIMARY KEY (id)
)  WITH (
 connector = 'postgres-cdc',
 hostname = '${PGHOST:localhost}',
 port = '${PGPORT:5432}',
 username = '${PGUSER:$USER}',
 password = '${PGPASSWORD:}',
 database.name = '${PGDATABASE:postgres}',
 schema.name = 'public',
 table.name = 'json_table',
 slot.name = 'json_table'
);

```

## High-Level Overview

This file (`cdc.load.slt`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 381
- Total characters: 9472
- Identifiers found: 49

### Extracted Identifiers

The following 49 identifiers were extracted from this file:

- `KEY`
- `WITH`
- `c_boolean`
- `c_int`
- `c_json`
- `c_json_array`
- `c_jsonb`
- `c_jsonb_array`
- `c_timestamp`
- `count`
- `current_mood`
- `customer_name`
- `dumb_publicaton`
- `email_address`
- `enriched_orders`
- `enum_table`
- `enum_to_varchar`
- `is_arrived`
- `json_table`
- `my_publicaton`
- `my_slot_partition`
- `mytable`
- `numeric_table`
- `numeric_to_rw_int256`
- `numeric_to_varchar`
- `order_date`
- `order_id`
- `order_status`
- `orders`
- `orders_2`
- `orders_cnt`
- `partitioned_timestamp_table`
- `partitioned_timestamp_table_2023`
- `partitioned_timestamp_table_2023_h1`
- `person_rw`
- `product_id`
- `products`
- `products_cnt`
- `reordered`
- `rw_publication_partition`
- `rw_publication_partition_root`
- `shipment_id`
- `shipments`
- `shipments_2`
- `shipments_cnt`
- `t1_rw`
- `tt3_rw`
- `upper_orders`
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
