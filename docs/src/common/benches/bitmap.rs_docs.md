# Documentation: bitmap.rs

## File Metadata
- **Path:** `src/common/benches/bitmap.rs`
- **Type:** .rs
- **Size:** 3683 characters, 95 lines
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

use criterion::{BatchSize, Criterion, black_box, criterion_group, criterion_main};
use itertools::Itertools;
use risingwave_common::bitmap::{Bitmap, BitmapIter};

fn bench_bitmap(c: &mut Criterion) {
    const CHUNK_SIZE: usize = 1024;
    let bytes = vec![0b00110011; CHUNK_SIZE / 8];
    let zeros = Bitmap::zeros(CHUNK_SIZE);
    let ones = Bitmap::ones(CHUNK_SIZE);
    let sparse = Bitmap::from_bytes(&[0x01; CHUNK_SIZE / 8]); // 1/16 set
    let dense = Bitmap::from_bytes(&[0x7f; CHUNK_SIZE / 8]); // 15/16 set
    let x = sparse.clone();
    let y = dense.clone();
    let i = 0x123;
    c.bench_function("zeros", |b| b.iter(|| Bitmap::zeros(CHUNK_SIZE)));
    c.bench_function("ones", |b| b.iter(|| Bitmap::ones(CHUNK_SIZE)));
    c.bench_function("from_bytes", |b| b.iter(|| Bitmap::from_bytes(&bytes)));
    c.bench_function("get_from_ones", |b| b.iter(|| ones.is_set(i)));
    c.bench_function("get", |b| b.iter(|| x.is_set(i)));
    c.bench_function("and", |b| b.iter(|| &x & &y));
    c.bench_function("or", |b| b.iter(|| &x | &y));
    c.bench_function("not", |b| b.iter(|| !&x));
    c.bench_function("eq", |b| b.iter(|| x == sparse));
    c.bench_function("iter", |b| b.iter(|| iter_all(x.iter())));
    c.bench_function("iter_on_ones", |b| b.iter(|| iter_all(ones.iter())));
    c.bench_function("iter_ones_on_zeros", |b| {
        b.iter(|| iter_all(zeros.iter_ones()))
    });
    c.bench_function("iter_ones_on_ones", |b| {
        b.iter(|| iter_all(ones.iter_ones()))
    });
    c.bench_function("iter_ones_on_sparse", |b| {
        b.iter(|| iter_all(sparse.iter_ones()))
    });
    c.bench_function("iter_ones_on_dense", |b| {
        b.iter(|| iter_all(dense.iter_ones()))
    });
    // target for iter_ones_on_ones
    c.bench_function("iter_range", |b| b.iter(|| iter_all(0..CHUNK_SIZE)));
}

/// Bench ~10 million records
fn bench_bitmap_iter(c: &mut Criterion) {
    const CHUNK_SIZE: usize = 1024;
    const N_CHUNKS: usize = 10_000;
    fn make_iterators(bitmaps: &[Bitmap]) -> Vec<BitmapIter<'_>> {
        bitmaps.iter().map(|bitmap| bitmap.iter()).collect_vec()
    }
    fn bench_bitmap_iter_inner(bench_id: &str, bitmap: Bitmap, c: &mut Criterion) {
        let bitmaps = vec![bitmap; N_CHUNKS];
        let make_iters = || make_iterators(&bitmaps);
        c.bench_function(bench_id, |b| {
            b.iter_batched(
                make_iters,
                |iters| {
                    for iter in iters {
                        for bit_flag in iter {
                            black_box(bit_flag);
                        }
                    }
                },
                BatchSize::SmallInput,
            )
        });
    }
    let zeros = Bitmap::zeros(CHUNK_SIZE);
    bench_bitmap_iter_inner("zeros_iter", zeros, c);
    let ones = Bitmap::ones(CHUNK_SIZE);
    bench_bitmap_iter_inner("ones_iter", ones, c);
}

/// Consume the iterator with blackbox.
fn iter_all(iter: impl Iterator) {
    for x in iter {
        black_box(x);
    }
}

criterion_group!(benches, bench_bitmap, bench_bitmap_iter);
criterion_main!(benches);

```

## High-Level Overview

This file (`bitmap.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 95
- Total characters: 3683
- Identifiers found: 36

### Extracted Identifiers

The following 36 identifiers were extracted from this file:

- `BatchSize`
- `BitmapIter`
- `RisingWave`
- `SmallInput`
- `bench_bitmap`
- `bench_bitmap_iter`
- `bench_bitmap_iter_inner`
- `bench_function`
- `bench_id`
- `bit_flag`
- `black_box`
- `clone`
- `collect_vec`
- `criterion_group`
- `criterion_main`
- `from_bytes`
- `get_from_ones`
- `is_set`
- `iter`
- `iter_all`
- `iter_batched`
- `iter_on_ones`
- `iter_ones`
- `iter_ones_on_dense`
- `iter_ones_on_ones`
- `iter_ones_on_sparse`
- `iter_ones_on_zeros`
- `iter_range`
- `make_iterators`
- `make_iters`
- `map`
- `ones`
- `ones_iter`
- `risingwave_common`
- `zeros`
- `zeros_iter`

## Code Structure

### Functions/Methods (5 found)

- `bench_bitmap()`
- `bench_bitmap_iter()`
- `make_iterators()`
- `bench_bitmap_iter_inner()`
- `iter_all()`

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
