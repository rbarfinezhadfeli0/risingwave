# Documentation: logical_file_scan.rs

## File Metadata
- **Path:** `src/frontend/src/optimizer/plan_node/logical_file_scan.rs`
- **Type:** .rs
- **Size:** 5473 characters, 175 lines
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

use pretty_xmlish::XmlNode;
use risingwave_common::bail;
use risingwave_common::catalog::Schema;

use super::generic::GenericPlanRef;
use super::utils::{Distill, childless_record};
use super::{
    BatchFileScan, ColPrunable, ExprRewritable, Logical, LogicalProject, PlanBase, PlanRef,
    PredicatePushdown, ToBatch, ToStream, generic,
};
use crate::OptimizerContextRef;
use crate::error::Result;
use crate::optimizer::plan_node::expr_visitable::ExprVisitable;
use crate::optimizer::plan_node::utils::column_names_pretty;
use crate::optimizer::plan_node::{
    ColumnPruningContext, LogicalFilter, PredicatePushdownContext, RewriteStreamContext,
    ToStreamContext,
};
use crate::utils::{ColIndexMapping, Condition};

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct LogicalFileScan {
    pub base: PlanBase<Logical>,
    pub core: generic::FileScanBackend,
}

impl LogicalFileScan {
    pub fn new_s3_logical_file_scan(
        ctx: OptimizerContextRef,
        schema: Schema,
        file_format: String,
        storage_type: String,
        s3_region: String,
        s3_access_key: String,
        s3_secret_key: String,
        file_location: Vec<String>,
        s3_endpoint: String,
    ) -> Self {
        assert!("parquet".eq_ignore_ascii_case(&file_format));
        assert!("s3".eq_ignore_ascii_case(&storage_type));
        let storage_type = generic::StorageType::S3;

        let core = generic::FileScanBackend::FileScan(generic::FileScan {
            schema,
            file_format: generic::FileFormat::Parquet,
            storage_type,
            s3_region,
            s3_access_key,
            s3_secret_key,
            file_location,
            ctx,
            s3_endpoint,
        });

        let base = PlanBase::new_logical_with_core(&core);

        LogicalFileScan { base, core }
    }

    pub fn new_gcs_logical_file_scan(
        ctx: OptimizerContextRef,
        schema: Schema,
        file_format: String,
        storage_type: String,
        credential: String,
        file_location: Vec<String>,
    ) -> Self {
        assert!("parquet".eq_ignore_ascii_case(&file_format));
        assert!("gcs".eq_ignore_ascii_case(&storage_type));

        let core = generic::FileScanBackend::GcsFileScan(generic::GcsFileScan {
            schema,
            file_format: generic::FileFormat::Parquet,
            storage_type: generic::StorageType::Gcs,
            credential,
            file_location,
            ctx,
        });

        let base = PlanBase::new_logical_with_core(&core);
        LogicalFileScan { base, core }
    }

    pub fn new_azblob_logical_file_scan(
        ctx: OptimizerContextRef,
        schema: Schema,
        file_format: String,
        storage_type: String,
        account_name: String,
        account_key: String,
        endpoint: String,
        file_location: Vec<String>,
    ) -> Self {
        assert!("parquet".eq_ignore_ascii_case(&file_format));
        assert!("azblob".eq_ignore_ascii_case(&storage_type));

        let core = generic::FileScanBackend::AzblobFileScan(generic::AzblobFileScan {
            schema,
            file_format: generic::FileFormat::Parquet,
            storage_type: generic::StorageType::Azblob,
            account_name,
            account_key,
            endpoint,
            file_location,
            ctx,
        });

        let base = PlanBase::new_logical_with_core(&core);

        LogicalFileScan { base, core }
    }
}

impl_plan_tree_node_for_leaf! {LogicalFileScan}
impl Distill for LogicalFileScan {
    fn distill<'a>(&self) -> XmlNode<'a> {
        let fields = vec![("columns", column_names_pretty(self.schema()))];
        childless_record("LogicalFileScan", fields)
    }
}

impl ColPrunable for LogicalFileScan {
    fn prune_col(&self, required_cols: &[usize], _ctx: &mut ColumnPruningContext) -> PlanRef {
        LogicalProject::with_out_col_idx(self.clone().into(), required_cols.iter().cloned()).into()
    }
}

impl ExprRewritable for LogicalFileScan {}

impl ExprVisitable for LogicalFileScan {}

impl PredicatePushdown for LogicalFileScan {
    fn predicate_pushdown(
        &self,
        predicate: Condition,
        _ctx: &mut PredicatePushdownContext,
    ) -> PlanRef {
        // No pushdown.
        LogicalFilter::create(self.clone().into(), predicate)
    }
}

impl ToBatch for LogicalFileScan {
    fn to_batch(&self) -> Result<PlanRef> {
        Ok(BatchFileScan::new(self.core.clone()).into())
    }
}

impl ToStream for LogicalFileScan {
    fn to_stream(&self, _ctx: &mut ToStreamContext) -> Result<PlanRef> {
        bail!("file_scan function is not supported in streaming mode")
    }

    fn logical_rewrite_for_stream(
        &self,
        _ctx: &mut RewriteStreamContext,
    ) -> Result<(PlanRef, ColIndexMapping)> {
        bail!("file_scan function is not supported in streaming mode")
    }
}

```

## High-Level Overview

This file (`logical_file_scan.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 175
- Total characters: 5473
- Identifiers found: 62

### Extracted Identifiers

The following 62 identifiers were extracted from this file:

- `AzblobFileScan`
- `BatchFileScan`
- `ColIndexMapping`
- `ColPrunable`
- `ColumnPruningContext`
- `ExprRewritable`
- `ExprVisitable`
- `FileFormat`
- `FileScan`
- `FileScanBackend`
- `GcsFileScan`
- `GenericPlanRef`
- `LogicalFileScan`
- `LogicalFilter`
- `LogicalProject`
- `OptimizerContextRef`
- `PartialEq`
- `PlanBase`
- `PlanRef`
- `PredicatePushdown`
- `PredicatePushdownContext`
- `RewriteStreamContext`
- `RisingWave`
- `StorageType`
- `ToBatch`
- `ToStream`
- `ToStreamContext`
- `XmlNode`
- `account_key`
- `account_name`
- `childless_record`
- `clone`
- `cloned`
- `column_names_pretty`
- `create`
- `derive`
- `distill`
- `eq_ignore_ascii_case`
- `expr_visitable`
- `file_format`
- `file_location`
- `file_scan`
- `impl_plan_tree_node_for_leaf`
- `into`
- `iter`
- `logical_rewrite_for_stream`
- `new`
- `new_azblob_logical_file_scan`
- `new_gcs_logical_file_scan`
- `new_logical_with_core`

_(... and 12 more)_

## Code Structure

### Functions/Methods (9 found)

- `new_s3_logical_file_scan()`
- `new_gcs_logical_file_scan()`
- `new_azblob_logical_file_scan()`
- `distill()`
- `prune_col()`
- `predicate_pushdown()`
- `to_batch()`
- `to_stream()`
- `logical_rewrite_for_stream()`

### Types/Classes (1 found)

- `LogicalFileScan`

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
