# Documentation: bench_compression.rs

## File Metadata
- **Path:** `src/storage/benches/bench_compression.rs`
- **Type:** .rs
- **Size:** 3489 characters, 113 lines
- **Language:** RS

## Original Source

```rs
// Copyright 2025 RisingWave Labs
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//     http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

use std::io::Write;

use bytes::BufMut;
use criterion::{BenchmarkId, Criterion, criterion_group, criterion_main};
use rand::prelude::StdRng;
use rand::{Rng, SeedableRng};

const TABLES_PER_SSTABLE: u32 = 10;
const KEYS_PER_TABLE: u64 = 100;

fn gen_dataset(vsize: usize) -> Vec<Vec<u8>> {
    let mut dataset = vec![];
    let mut rng = StdRng::seed_from_u64(0);
    for t in 1..=TABLES_PER_SSTABLE {
        for i in 1..=KEYS_PER_TABLE {
            let mut v = vec![0; vsize];
            rng.fill(&mut v[..]);
            let mut buf = vec![];
            buf.put_u32(t); // table id
            buf.put_u64(i); // key
            buf.put_u32(0); // cell idx
            buf.put_slice(&v); // value
            dataset.push(buf)
        }
    }
    dataset
}

fn gen_data(dataset: &[Vec<u8>]) -> Vec<u8> {
    let mut data = vec![];
    for entry in dataset {
        data.put_slice(entry);
    }
    data
}

fn block_compression(data: Vec<u8>) -> Vec<u8> {
    let mut encoder = lz4::EncoderBuilder::new().level(4).build(vec![]).unwrap();
    encoder.write_all(&data).unwrap();
    let (buf, result) = encoder.finish();
    result.unwrap();
    buf
}

fn stream_compression(dataset: Vec<Vec<u8>>) -> Vec<u8> {
    let buf = vec![];
    let mut encoder = lz4::EncoderBuilder::new().level(4).build(buf).unwrap();
    for entry in dataset {
        encoder.write_all(&entry).unwrap();
    }
    let (buf, result) = encoder.finish();
    result.unwrap();
    buf
}

fn bench_compression(c: &mut Criterion) {
    for vsize in [8, 16, 32, 64] {
        let dataset = gen_dataset(vsize);
        let data = gen_data(&dataset);

        c.bench_with_input(
            BenchmarkId::new(format!("buffer - vsize: {}B", vsize), ""),
            &dataset,
            |b, dataset| b.iter(|| gen_data(dataset)),
        );

        c.bench_with_input(
            BenchmarkId::new(format!("block compression - vsize: {}B", vsize), ""),
            &data,
            |b, data| b.iter(|| block_compression(data.clone())),
        );

        c.bench_with_input(
            BenchmarkId::new(format!("stream compression - vsize: {}B", vsize), ""),
            &dataset,
            |b, dataset| b.iter(|| stream_compression(dataset.clone())),
        );

        let uncompressed = data.len();
        let block_compressed = block_compression(data).len();
        let stream_compressed = stream_compression(dataset).len();

        println!("uncompressed size: {}", uncompressed);
        println!(
            "block compressed size: {}, rate: {:.3}",
            block_compressed,
            block_compressed as f64 / uncompressed as f64
        );
        println!(
            "stream compressed size: {}, rate: {:.3}",
            stream_compressed,
            stream_compressed as f64 / uncompressed as f64
        );
    }
}

criterion_group!(benches, bench_compression);
criterion_main!(benches);

```

## High-Level Overview

This file (`bench_compression.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 113
- Total characters: 3489
- Identifiers found: 32

### Extracted Identifiers

The following 32 identifiers were extracted from this file:

- `BenchmarkId`
- `BufMut`
- `EncoderBuilder`
- `RisingWave`
- `SeedableRng`
- `StdRng`
- `bench_compression`
- `bench_with_input`
- `block_compressed`
- `block_compression`
- `build`
- `clone`
- `criterion_group`
- `criterion_main`
- `fill`
- `finish`
- `gen_data`
- `gen_dataset`
- `iter`
- `len`
- `let`
- `level`
- `new`
- `push`
- `put_slice`
- `put_u32`
- `put_u64`
- `seed_from_u64`
- `stream_compressed`
- `stream_compression`
- `unwrap`
- `write_all`

## Code Structure

### Functions/Methods (5 found)

- `gen_dataset()`
- `gen_data()`
- `block_compression()`
- `stream_compression()`
- `bench_compression()`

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
