# Documentation: python.rs

## File Metadata
- **Path:** `src/expr/impl/src/udf/python.rs`
- **Type:** .rs
- **Size:** 3326 characters, 99 lines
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

use arrow_schema_udf::{DataType, Field};
use arrow_udf_runtime::CallMode;
use arrow_udf_runtime::python::Runtime;
use futures_util::StreamExt;
use risingwave_common::array::arrow::{UdfArrowConvert, UdfToArrow, arrow_schema_udf};

use super::*;

#[linkme::distributed_slice(UDF_IMPLS)]
static PYTHON: UdfImplDescriptor = UdfImplDescriptor {
    match_fn: |language, _runtime, link| language == "python" && link.is_none(),
    create_fn: |opts| {
        Ok(CreateFunctionOutput {
            name_in_runtime: opts.name.to_owned(),
            body: Some(opts.as_.context("AS must be specified")?.to_owned()),
            compressed_binary: None,
        })
    },
    build_fn: |opts| {
        let mut runtime = Runtime::builder().build()?;
        if opts.kind.is_aggregate() {
            runtime.add_aggregate(
                opts.name_in_runtime,
                Field::new("state", DataType::Binary, true).with_metadata(
                    [("ARROW:extension:name".into(), "arrowudf.pickle".into())].into(),
                ),
                UdfArrowConvert::default().to_arrow_field("", opts.return_type)?,
                CallMode::CalledOnNullInput,
                opts.body.context("body is required")?,
            )?;
        } else {
            runtime.add_function(
                opts.name_in_runtime,
                UdfArrowConvert::default().to_arrow_field("", opts.return_type)?,
                CallMode::CalledOnNullInput,
                opts.body.context("body is required")?,
            )?;
        }
        Ok(Box::new(PythonFunction {
            runtime,
            name: opts.name_in_runtime.to_owned(),
        }))
    },
};

#[derive(Debug)]
struct PythonFunction {
    runtime: Runtime,
    name: String,
}

#[async_trait::async_trait]
impl UdfImpl for PythonFunction {
    async fn call(&self, input: &RecordBatch) -> Result<RecordBatch> {
        self.runtime.call(&self.name, input)
    }

    async fn call_table_function<'a>(
        &'a self,
        input: &'a RecordBatch,
    ) -> Result<BoxStream<'a, Result<RecordBatch>>> {
        self.runtime
            .call_table_function(&self.name, input, 1024)
            .map(|s| futures_util::stream::iter(s).boxed())
    }

    async fn call_agg_create_state(&self) -> Result<ArrayRef> {
        self.runtime.create_state(&self.name)
    }

    async fn call_agg_accumulate_or_retract(
        &self,
        state: &ArrayRef,
        ops: &BooleanArray,
        input: &RecordBatch,
    ) -> Result<ArrayRef> {
        self.runtime
            .accumulate_or_retract(&self.name, state, ops, input)
    }

    async fn call_agg_finish(&self, state: &ArrayRef) -> Result<ArrayRef> {
        self.runtime.finish(&self.name, state)
    }
}

```

## High-Level Overview

This file (`python.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 99
- Total characters: 3326
- Identifiers found: 53

### Extracted Identifiers

The following 53 identifiers were extracted from this file:

- `ArrayRef`
- `BooleanArray`
- `BoxStream`
- `CallMode`
- `CalledOnNullInput`
- `CreateFunctionOutput`
- `DataType`
- `PythonFunction`
- `RecordBatch`
- `RisingWave`
- `Some`
- `StreamExt`
- `UdfArrowConvert`
- `UdfImpl`
- `UdfImplDescriptor`
- `UdfToArrow`
- `accumulate_or_retract`
- `add_aggregate`
- `add_function`
- `arrow_schema_udf`
- `arrow_udf_runtime`
- `async_trait`
- `boxed`
- `build`
- `build_fn`
- `builder`
- `call`
- `call_agg_accumulate_or_retract`
- `call_agg_create_state`
- `call_agg_finish`
- `call_table_function`
- `compressed_binary`
- `context`
- `create_fn`
- `create_state`
- `default`
- `derive`
- `distributed_slice`
- `finish`
- `futures_util`
- `into`
- `is_aggregate`
- `is_none`
- `iter`
- `map`
- `match_fn`
- `name_in_runtime`
- `new`
- `return_type`
- `risingwave_common`

_(... and 3 more)_

## Code Structure

### Functions/Methods (5 found)

- `call()`
- `call_table_function()`
- `call_agg_create_state()`
- `call_agg_accumulate_or_retract()`
- `call_agg_finish()`

### Types/Classes (1 found)

- `PythonFunction`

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
