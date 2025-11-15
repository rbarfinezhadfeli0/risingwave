# Documentation: create_sources.slt.part

## File Metadata
- **Path:** `e2e_test/ch_benchmark/create_sources.slt.part`
- **Type:** .part
- **Size:** 5418 characters, 228 lines
- **Language:** PART

## Original Source

```part
statement ok
CREATE TABLE customer (
    c_id INTEGER,
    c_d_id INTEGER,
    c_w_id INTEGER,
    c_first VARCHAR,
    c_middle VARCHAR,
    c_last VARCHAR,
    c_street_1 VARCHAR,
    c_street_2 VARCHAR,
    c_city VARCHAR,
    c_state VARCHAR,
    c_zip VARCHAR,
    c_phone VARCHAR,
    c_since TIMESTAMP,
    c_credit VARCHAR,
    c_credit_lim REAL,
    c_discount REAL,
    c_balance REAL,
    c_ytd_payment REAL,
    c_payment_cnt INTEGER,
    c_delivery_cnt INTEGER,
    c_data VARCHAR,
    c_n_nationkey INTEGER,
    PRIMARY KEY (c_id, c_d_id, c_w_id)
) with (
    connector = 'kafka',
    topic = 'customer',
    properties.bootstrap.server = 'message_queue:29092',
    scan.startup.mode = 'earliest'
) FORMAT DEBEZIUM ENCODE JSON;

statement ok
CREATE TABLE district (
    d_id INTEGER,
    d_w_id INTEGER,
    d_name VARCHAR,
    d_street_1 VARCHAR,
    d_street_2 VARCHAR,
    d_city VARCHAR,
    d_state VARCHAR,
    d_zip VARCHAR,
    d_tax REAL,
    d_ytd REAL,
    d_next_o_id INTEGER,
    PRIMARY KEY (d_id, d_w_id)
) with (
    connector = 'kafka',
    topic = 'district',
    properties.bootstrap.server = 'message_queue:29092',
    scan.startup.mode = 'earliest'
) FORMAT DEBEZIUM ENCODE JSON;

statement ok
CREATE TABLE history (
    h_c_id INTEGER,
    h_c_d_id INTEGER,
    h_c_w_id INTEGER,
    h_d_id INTEGER,
    h_w_id INTEGER,
    h_date VARCHAR,
    h_amount REAL,
    h_data VARCHAR,
    PRIMARY KEY(h_c_id,h_c_d_id,h_c_w_id,h_d_id,h_w_id,h_date,h_amount,h_data)
) with (
    connector = 'kafka',
    topic = 'history',
    properties.bootstrap.server = 'message_queue:29092',
    scan.startup.mode = 'earliest'
) FORMAT DEBEZIUM ENCODE JSON;

statement ok
CREATE TABLE item (
    i_id INTEGER,
    i_im_id INTEGER,
    i_name VARCHAR,
    i_price REAL,
    i_data VARCHAR,
    PRIMARY KEY (i_id)
) with (
    connector = 'kafka',
    topic = 'item',
    properties.bootstrap.server = 'message_queue:29092',
    scan.startup.mode = 'earliest'
) FORMAT DEBEZIUM ENCODE JSON;

statement ok
CREATE TABLE neworder (
    no_o_id INTEGER,
    no_d_id INTEGER,
    no_w_id INTEGER,
    PRIMARY KEY (no_o_id, no_d_id, no_w_id)
) with (
    connector = 'kafka',
    topic = 'neworder',
    properties.bootstrap.server = 'message_queue:29092',
    scan.startup.mode = 'earliest'
) FORMAT DEBEZIUM ENCODE JSON;

statement ok
CREATE TABLE orderline (
    ol_o_id INTEGER,
    ol_d_id INTEGER,
    ol_w_id INTEGER,
    ol_number INTEGER,
    ol_i_id INTEGER,
    ol_supply_w_id INTEGER,
    ol_delivery_d VARCHAR,
    ol_quantity INTEGER,
    ol_amount DECIMAL,
    ol_dist_info VARCHAR,
    PRIMARY KEY (ol_o_id, ol_d_id, ol_w_id, ol_number)
) with (
    connector = 'kafka',
    topic = 'orderline',
    properties.bootstrap.server = 'message_queue:29092',
    scan.startup.mode = 'earliest'
) FORMAT DEBEZIUM ENCODE JSON;

statement ok
CREATE TABLE orders (
    o_id INTEGER,
    o_d_id INTEGER,
    o_w_id INTEGER,
    o_c_id INTEGER,
    o_entry_d VARCHAR,
    o_carrier_id INTEGER,
    o_ol_cnt INTEGER,
    o_all_local INTEGER,
    PRIMARY KEY (o_id, o_d_id, o_w_id)
) with (
    connector = 'kafka',
    topic = 'orders',
    properties.bootstrap.server = 'message_queue:29092',
    scan.startup.mode = 'earliest'
) FORMAT DEBEZIUM ENCODE JSON;

statement ok
CREATE TABLE stock (
    s_i_id INTEGER,
    s_w_id INTEGER,
    s_quantity INTEGER,
    s_dist_01 VARCHAR,
    s_dist_02 VARCHAR,
    s_dist_03 VARCHAR,
    s_dist_04 VARCHAR,
    s_dist_05 VARCHAR,
    s_dist_06 VARCHAR,
    s_dist_07 VARCHAR,
    s_dist_08 VARCHAR,
    s_dist_09 VARCHAR,
    s_dist_10 VARCHAR,
    s_ytd INTEGER,
    s_order_cnt INTEGER,
    s_remote_cnt INTEGER,
    s_data VARCHAR,
    s_su_suppkey INTEGER,
    PRIMARY KEY (s_i_id, s_w_id)
) with (
    connector = 'kafka',
    topic = 'stock',
    properties.bootstrap.server = 'message_queue:29092',
    scan.startup.mode = 'earliest'
) FORMAT DEBEZIUM ENCODE JSON;

statement ok
CREATE TABLE warehouse (
    w_id INTEGER,
    w_name VARCHAR,
    w_street_1 VARCHAR,
    w_street_2 VARCHAR,
    w_city VARCHAR,
    w_state VARCHAR,
    w_zip VARCHAR,
    w_tax REAL,
    w_YTD REAL,
    PRIMARY KEY (w_id)
) with (
    connector = 'kafka',
    topic = 'warehouse',
    properties.bootstrap.server = 'message_queue:29092',
    scan.startup.mode = 'earliest'
) FORMAT DEBEZIUM ENCODE JSON;

statement ok
CREATE TABLE supplier (
    SU_SUPPKEY SMALLINT,
    SU_NAME VARCHAR,
    SU_ADDRESS VARCHAR,
    SU_NATIONKEY INTEGER,
    SU_PHONE VARCHAR,
    SU_ACCTBAL REAL,
    SU_COMMENT VARCHAR,
    PRIMARY KEY(SU_SUPPKEY)
) with (
    connector = 'kafka',
    topic = 'supplier',
    properties.bootstrap.server = 'message_queue:29092',
    scan.startup.mode = 'earliest'
) FORMAT DEBEZIUM ENCODE JSON;

statement ok
CREATE TABLE region (
    R_REGIONKEY INTEGER,
    R_NAME VARCHAR,
    R_COMMENT VARCHAR,
    PRIMARY KEY (R_REGIONKEY)
) with (
     connector = 'kafka',
     topic = 'region',
     properties.bootstrap.server = 'message_queue:29092',
     scan.startup.mode = 'earliest'
) FORMAT DEBEZIUM ENCODE JSON;

statement ok
CREATE TABLE nation (
    N_NATIONKEY INTEGER,
    N_NAME VARCHAR,
    N_REGIONKEY INTEGER,
    N_COMMENT VARCHAR,
    PRIMARY KEY (N_NATIONKEY)
) with (
     connector = 'kafka',
     topic = 'nation',
     properties.bootstrap.server = 'message_queue:29092',
     scan.startup.mode = 'earliest'
) FORMAT DEBEZIUM ENCODE JSON;

```

## High-Level Overview

This file (`create_sources.slt.part`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 228
- Total characters: 5418
- Identifiers found: 92

### Extracted Identifiers

The following 92 identifiers were extracted from this file:

- `KEY`
- `c_balance`
- `c_city`
- `c_credit`
- `c_credit_lim`
- `c_d_id`
- `c_data`
- `c_delivery_cnt`
- `c_discount`
- `c_first`
- `c_id`
- `c_last`
- `c_middle`
- `c_n_nationkey`
- `c_payment_cnt`
- `c_phone`
- `c_since`
- `c_state`
- `c_w_id`
- `c_ytd_payment`
- `c_zip`
- `customer`
- `d_city`
- `d_id`
- `d_name`
- `d_next_o_id`
- `d_state`
- `d_tax`
- `d_w_id`
- `d_ytd`
- `d_zip`
- `district`
- `h_amount`
- `h_c_d_id`
- `h_c_id`
- `h_c_w_id`
- `h_d_id`
- `h_data`
- `h_date`
- `h_w_id`
- `history`
- `i_data`
- `i_id`
- `i_im_id`
- `i_name`
- `i_price`
- `item`
- `message_queue`
- `nation`
- `neworder`

_(... and 42 more)_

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
