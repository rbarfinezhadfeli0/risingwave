# Documentation: json_parser_case_insensitive.rs

## File Metadata
- **Path:** `src/connector/benches/json_parser_case_insensitive.rs`
- **Type:** .rs
- **Size:** 4766 characters, 127 lines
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

//! Benchmarking JSON parsers for scenarios with exact key matches and case-insensitive key matches.

use criterion::{BatchSize, BenchmarkId, Criterion, criterion_group, criterion_main};
use futures::StreamExt;
use maplit::hashmap;
use rand::Rng;
use risingwave_common::types::DataType;
use risingwave_connector::parser::{
    ByteStreamSourceParserImpl, CommonParserConfig, ParserConfig, SpecificParserConfig,
};
use risingwave_connector::source::{SourceColumnDesc, SourceMessage};
use serde_json::json;
use tokio::runtime::Runtime;

type Input = Vec<Vec<SourceMessage>>;
type Parser = ByteStreamSourceParserImpl;

fn gen_input(mode: &str, chunk_size: usize, chunk_num: usize) -> Input {
    let mut input = Vec::with_capacity(chunk_num);
    for _ in 0..chunk_num {
        let mut input_inner = Vec::with_capacity(chunk_size);
        for _ in 0..chunk_size {
            let payload = match mode {
                "match" => r#"{"alpha": 1, "bravo": 2, "charlie": 3, "delta": 4}"#
                    .as_bytes()
                    .to_vec(),
                "mismatch" => {
                    let convert_case = |s: &str| -> String {
                        let mut rng = rand::rng();
                        let mut result = "".to_owned();
                        for char in s.chars() {
                            if rng.random_bool(0.5) {
                                result.push(char.to_uppercase().to_string().parse().unwrap());
                            } else {
                                result.push(char.to_lowercase().to_string().parse().unwrap());
                            }
                        }
                        result
                    };
                    let value = hashmap! {
                        convert_case("alpha") => json!(1),
                        convert_case("bravo") => json!(2),
                        convert_case("charlie") => json!(3),
                        convert_case("delta") => json!(4),
                    };
                    serde_json::to_string(&value).unwrap().as_bytes().to_vec()
                }
                _ => unreachable!(),
            };
            input_inner.push(SourceMessage {
                payload: Some(payload),
                ..SourceMessage::dummy()
            });
        }
        input.push(input_inner);
    }
    input
}

fn create_parser(chunk_size: usize, chunk_num: usize, mode: &str) -> (Parser, Input) {
    let desc = vec![
        SourceColumnDesc::simple("alpha", DataType::Int16, 0.into()),
        SourceColumnDesc::simple("bravo", DataType::Int32, 1.into()),
        SourceColumnDesc::simple("charlie", DataType::Int64, 2.into()),
        SourceColumnDesc::simple("delta", DataType::Int64, 3.into()),
    ];
    let config = ParserConfig {
        common: CommonParserConfig { rw_columns: desc },
        specific: SpecificParserConfig::DEFAULT_PLAIN_JSON,
    };
    let parser = ByteStreamSourceParserImpl::create_for_test(config).unwrap();
    let input = gen_input(mode, chunk_size, chunk_num);
    (parser, input)
}

async fn parse(parser: Parser, input: Input) {
    parser
        .parse_stream(futures::stream::iter(input.into_iter().map(Ok)).boxed())
        .count() // consume the stream
        .await;
}

fn do_bench(c: &mut Criterion, mode: &str) {
    const TOTAL_SIZE: usize = 1024 * 1024usize;
    let rt = Runtime::new().unwrap();

    for chunk_size in &[32, 128, 512, 1024, 2048, 4096] {
        c.bench_with_input(
            BenchmarkId::new("ParseMatchCase", chunk_size),
            chunk_size,
            |b, &chunk_size| {
                let chunk_num = TOTAL_SIZE / chunk_size;
                b.to_async(&rt).iter_batched(
                    || create_parser(chunk_size, chunk_num, mode),
                    |(parser, input)| parse(parser, input),
                    BatchSize::SmallInput,
                );
            },
        );
    }
}

fn bench_parse_match_case(c: &mut Criterion) {
    do_bench(c, "match");
}

fn bench_parse_mismatch_case(c: &mut Criterion) {
    do_bench(c, "mismatch");
}

criterion_group!(benches, bench_parse_match_case, bench_parse_mismatch_case);
criterion_main!(benches);

```

## High-Level Overview

This file (`json_parser_case_insensitive.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 127
- Total characters: 4766
- Identifiers found: 58

### Extracted Identifiers

The following 58 identifiers were extracted from this file:

- `BatchSize`
- `BenchmarkId`
- `ByteStreamSourceParserImpl`
- `CommonParserConfig`
- `DataType`
- `Input`
- `ParseMatchCase`
- `Parser`
- `ParserConfig`
- `RisingWave`
- `SmallInput`
- `Some`
- `SourceColumnDesc`
- `SourceMessage`
- `SpecificParserConfig`
- `StreamExt`
- `as_bytes`
- `bench_parse_match_case`
- `bench_parse_mismatch_case`
- `bench_with_input`
- `boxed`
- `chars`
- `chunk_num`
- `chunk_size`
- `convert_case`
- `count`
- `create_for_test`
- `create_parser`
- `criterion_group`
- `criterion_main`
- `do_bench`
- `dummy`
- `gen_input`
- `input_inner`
- `into`
- `into_iter`
- `iter`
- `iter_batched`
- `map`
- `new`
- `parse`
- `parse_stream`
- `push`
- `random_bool`
- `risingwave_common`
- `risingwave_connector`
- `rng`
- `rw_columns`
- `serde_json`
- `simple`

_(... and 8 more)_

## Code Structure

### Functions/Methods (6 found)

- `gen_input()`
- `create_parser()`
- `parse()`
- `do_bench()`
- `bench_parse_match_case()`
- `bench_parse_mismatch_case()`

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
