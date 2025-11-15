# Documentation: lib.rs

## File Metadata
- **Path:** `e2e_test/udf/embedded_wasm/src/lib.rs`
- **Type:** .rs
- **Size:** 3145 characters, 126 lines
- **Language:** RS

## Original Source

```rs
use arrow_udf::function;
use arrow_udf::types::StructType;
use chrono::{NaiveDate, NaiveDateTime, NaiveTime};
use rust_decimal::Decimal;

#[function("count_char(varchar, varchar) -> int")]
fn count_char(s: &str, c: &str) -> i32 {
    s.matches(c).count() as i32
}

#[function("int_42() -> int")]
fn int_42() -> i32 {
    42
}

#[function("gcd(int, int) -> int")]
fn gcd(mut a: i32, mut b: i32) -> i32 {
    while b != 0 {
        let t = b;
        b = a % b;
        a = t;
    }
    a
}

#[function("gcd(int, int, int) -> int")]
fn gcd3(a: i32, b: i32, c: i32) -> i32 {
    gcd(gcd(a, b), c)
}

#[function("sleep(int) -> int")]
fn sleep(second: i32) -> i32 {
    std::thread::sleep(std::time::Duration::from_secs(second as u64));
    0
}

#[function("segfault() -> int")]
fn segfault() -> i32 {
    unsafe { (usize::MAX as *const i32).read_volatile() }
}

#[function("oom() -> int")]
fn oom() -> i32 {
    _ = vec![0u8; usize::MAX];
    0
}

#[function("create_file() -> int")]
fn create_file() -> i32 {
    std::fs::File::create("test").unwrap();
    0
}

#[function("length(varchar) -> int")]
#[function("length(bytea) -> int")]
fn length(s: impl AsRef<[u8]>) -> i32 {
    s.as_ref().len() as i32
}

#[derive(StructType)]
struct TcpInfo {
    src_addr: String,
    dst_addr: String,
    src_port: i16,
    dst_port: i16,
}

#[function("extract_tcp_info(bytea) -> struct TcpInfo")]
fn extract_tcp_info(tcp_packet: &[u8]) -> TcpInfo {
    let src_addr = std::net::Ipv4Addr::from(<[u8; 4]>::try_from(&tcp_packet[12..16]).unwrap());
    let dst_addr = std::net::Ipv4Addr::from(<[u8; 4]>::try_from(&tcp_packet[16..20]).unwrap());
    let src_port = u16::from_be_bytes(<[u8; 2]>::try_from(&tcp_packet[20..22]).unwrap());
    let dst_port = u16::from_be_bytes(<[u8; 2]>::try_from(&tcp_packet[22..24]).unwrap());
    TcpInfo {
        src_addr: src_addr.to_string(),
        dst_addr: dst_addr.to_string(),
        src_port: src_port as i16,
        dst_port: dst_port as i16,
    }
}

#[function("decimal_add(decimal, decimal) -> decimal")]
fn decimal_add(a: Decimal, b: Decimal) -> Decimal {
    a + b
}

#[function("datetime(date, time) -> timestamp")]
fn datetime(date: NaiveDate, time: NaiveTime) -> NaiveDateTime {
    NaiveDateTime::new(date, time)
}

#[function("jsonb_access(json, int) -> json")]
fn jsonb_access(json: serde_json::Value, index: i32) -> Option<serde_json::Value> {
    json.get(index as usize).cloned()
}

#[function("sum_array(int[]) -> int")]
fn sum_array(xs: &[i32]) -> i32 {
    xs.iter().sum()
}

#[derive(StructType)]
struct KeyValue<'a> {
    key: &'a str,
    value: &'a str,
}

#[function("key_value(varchar) -> struct KeyValue")]
fn key_value(kv: &str) -> Option<KeyValue<'_>> {
    let (key, value) = kv.split_once('=')?;
    Some(KeyValue { key, value })
}

#[function("series(int) -> setof int")]
fn series(n: i32) -> impl Iterator<Item = i32> {
    0..n
}

#[function("key_values(varchar) -> setof struct KeyValue")]
fn key_values(kv: &str) -> impl Iterator<Item = KeyValue<'_>> {
    kv.split(',').filter_map(|kv| {
        kv.split_once('=')
            .map(|(key, value)| KeyValue { key, value })
    })
}

```

## High-Level Overview

This file (`lib.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 126
- Total characters: 3145
- Identifiers found: 57

### Extracted Identifiers

The following 57 identifiers were extracted from this file:

- `AsRef`
- `KeyValue`
- `NaiveDate`
- `NaiveDateTime`
- `NaiveTime`
- `Some`
- `StructType`
- `TcpInfo`
- `arrow_udf`
- `as_ref`
- `cloned`
- `count`
- `count_char`
- `create`
- `create_file`
- `datetime`
- `decimal_add`
- `derive`
- `dst_addr`
- `dst_port`
- `extract_tcp_info`
- `filter_map`
- `from`
- `from_be_bytes`
- `from_secs`
- `function`
- `gcd`
- `gcd3`
- `get`
- `int_42`
- `iter`
- `jsonb_access`
- `key_value`
- `key_values`
- `len`
- `length`
- `let`
- `map`
- `matches`
- `new`
- `oom`
- `read_volatile`
- `rust_decimal`
- `segfault`
- `serde_json`
- `series`
- `sleep`
- `split`
- `split_once`
- `src_addr`

_(... and 7 more)_

## Code Structure

### Functions/Methods (17 found)

- `count_char()`
- `int_42()`
- `gcd()`
- `gcd3()`
- `sleep()`
- `segfault()`
- `oom()`
- `create_file()`
- `length()`
- `extract_tcp_info()`
- `decimal_add()`
- `datetime()`
- `jsonb_access()`
- `sum_array()`
- `key_value()`
- `series()`
- `key_values()`

### Types/Classes (5 found)

- `TcpInfo`
- `TcpInfo`
- `KeyValue`
- `KeyValue`
- `KeyValue`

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
