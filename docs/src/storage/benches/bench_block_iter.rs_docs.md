# Documentation: bench_block_iter.rs

## File Metadata
- **Path:** `src/storage/benches/bench_block_iter.rs`
- **Type:** .rs
- **Size:** 5416 characters, 171 lines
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

use std::sync::LazyLock;

use bytes::{BufMut, Bytes, BytesMut};
use criterion::{BenchmarkId, Criterion, criterion_group, criterion_main};
use risingwave_hummock_sdk::key::FullKey;
use risingwave_storage::hummock::{
    Block, BlockBuilder, BlockBuilderOptions, BlockHolder, BlockIterator, CompressionAlgorithm,
};

const TABLES_PER_SSTABLE: u32 = 10;
const KEYS_PER_TABLE: u64 = 100;
const RESTART_INTERVAL: usize = 16;
const BLOCK_CAPACITY: usize = TABLES_PER_SSTABLE as usize * KEYS_PER_TABLE as usize * 64;
const EXCHANGE_INTERVAL: usize = RESTART_INTERVAL / 2;

fn block_iter_next(block: BlockHolder) {
    let mut iter = BlockIterator::new(block);
    iter.seek_to_first();
    while iter.is_valid() {
        iter.next();
    }
}

fn block_iter_prev(block: BlockHolder) {
    let mut iter = BlockIterator::new(block);
    iter.seek_to_last();
    while iter.is_valid() {
        iter.prev();
    }
}

fn bench_block_iter(c: &mut Criterion) {
    let data = build_block_data(TABLES_PER_SSTABLE, KEYS_PER_TABLE);

    println!("block size: {}", data.len());

    c.bench_with_input(
        BenchmarkId::new(
            format!(
                "block_iter_next_{}_tables_x_{}_keys",
                TABLES_PER_SSTABLE, KEYS_PER_TABLE
            ),
            "",
        ),
        &data,
        |b, data| {
            b.iter(|| {
                let block = BlockHolder::from_owned_block(Box::new(
                    Block::decode(data.clone(), data.len()).unwrap(),
                ));
                block_iter_next(block)
            });
        },
    );

    c.bench_with_input(
        BenchmarkId::new(
            format!(
                "block_iter_prev_{}_tables_x_{}_keys",
                TABLES_PER_SSTABLE, KEYS_PER_TABLE
            ),
            "",
        ),
        &data,
        |b, data| {
            b.iter(|| {
                let block = BlockHolder::from_owned_block(Box::new(
                    Block::decode(data.clone(), data.len()).unwrap(),
                ));
                block_iter_prev(block)
            });
        },
    );

    let l = data.len();
    let block = BlockHolder::from_owned_block(Box::new(Block::decode(data, l).unwrap()));
    let mut iter = BlockIterator::new(block);
    let mut item_count = 0;
    let mut ext_index = 0;
    let (mut k_ext, mut v_ext) = (&DATA_LEN_SET[ext_index].0, &DATA_LEN_SET[ext_index].1);

    iter.seek_to_first();
    for t in 1..=TABLES_PER_SSTABLE {
        for i in 1..=KEYS_PER_TABLE {
            item_count += 1;

            if item_count % EXCHANGE_INTERVAL == 0 {
                ext_index = (ext_index + 1) % DATA_LEN_SET.len();
                (k_ext, v_ext) = (&DATA_LEN_SET[ext_index].0, &DATA_LEN_SET[ext_index].1);
            }

            assert_eq!(iter.key(), FullKey::decode(&key(t, i, k_ext)));
            assert_eq!(iter.value(), value(i, v_ext).to_vec());
            iter.next();
        }
    }
    assert!(!iter.is_valid());
}

criterion_group!(benches, bench_block_iter);
criterion_main!(benches);

static DATA_LEN_SET: LazyLock<Vec<(Vec<u8>, Vec<u8>)>> = LazyLock::new(|| {
    vec![
        (vec![b'a'; 10], vec![b'a'; 10]),       // U8U8
        (vec![b'a'; 10], vec![b'a'; 300]),      // U8U16
        (vec![b'a'; 100], vec![b'a'; 65550]),   // U8U32
        (vec![b'a'; 300], vec![b'a'; 100]),     // U16U8
        (vec![b'a'; 300], vec![b'a'; 300]),     // U16U16
        (vec![b'a'; 300], vec![b'a'; 65550]),   // U16U32
        (vec![b'a'; 65550], vec![b'a'; 100]),   // U32U8
        (vec![b'a'; 65550], vec![b'a'; 300]),   // U32U16
        (vec![b'a'; 65550], vec![b'a'; 65550]), // U32U32
    ]
});

fn build_block_data(t: u32, i: u64) -> Bytes {
    let options = BlockBuilderOptions {
        capacity: BLOCK_CAPACITY,
        compression_algorithm: CompressionAlgorithm::None,
        restart_interval: RESTART_INTERVAL,
    };
    let mut builder = BlockBuilder::new(options);
    let mut item_count = 0;
    let mut ext_index = 0;
    let (mut k_ext, mut v_ext) = (&DATA_LEN_SET[ext_index].0, &DATA_LEN_SET[ext_index].1);

    for tt in 1..=t {
        for ii in 1..=i {
            item_count += 1;

            if item_count % EXCHANGE_INTERVAL == 0 {
                ext_index = (ext_index + 1) % DATA_LEN_SET.len();
                (k_ext, v_ext) = (&DATA_LEN_SET[ext_index].0, &DATA_LEN_SET[ext_index].1);
            }

            builder.add_for_test(FullKey::decode(&key(tt, ii, k_ext)), &value(ii, v_ext));
        }
    }
    Bytes::from(builder.build().to_vec())
}

fn key(t: u32, i: u64, ext: &[u8]) -> Bytes {
    let mut buf = BytesMut::new();
    buf.put_slice(ext);
    buf.put_u32(t);
    buf.put_u64(i);
    buf.freeze()
}

fn value(i: u64, ext: &[u8]) -> Bytes {
    let mut buf = BytesMut::new();
    buf.put_u64(i);
    buf.put(ext);
    buf.freeze()
}

```

## High-Level Overview

This file (`bench_block_iter.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 171
- Total characters: 5416
- Identifiers found: 59

### Extracted Identifiers

The following 59 identifiers were extracted from this file:

- `BenchmarkId`
- `BlockBuilder`
- `BlockBuilderOptions`
- `BlockHolder`
- `BlockIterator`
- `BufMut`
- `BytesMut`
- `CompressionAlgorithm`
- `FullKey`
- `LazyLock`
- `RisingWave`
- `U16U16`
- `U16U32`
- `U16U8`
- `U32U16`
- `U32U8`
- `U8U16`
- `U8U32`
- `U8U8`
- `add_for_test`
- `assert_eq`
- `bench_block_iter`
- `bench_with_input`
- `block_iter_next`
- `block_iter_prev`
- `build`
- `build_block_data`
- `clone`
- `compression_algorithm`
- `criterion_group`
- `criterion_main`
- `decode`
- `ext_index`
- `freeze`
- `from`
- `from_owned_block`
- `is_valid`
- `item_count`
- `iter`
- `k_ext`
- `key`
- `len`
- `let`
- `new`
- `next`
- `prev`
- `put`
- `put_slice`
- `put_u32`
- `put_u64`

_(... and 9 more)_

## Code Structure

### Functions/Methods (6 found)

- `block_iter_next()`
- `block_iter_prev()`
- `bench_block_iter()`
- `build_block_data()`
- `key()`
- `value()`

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
