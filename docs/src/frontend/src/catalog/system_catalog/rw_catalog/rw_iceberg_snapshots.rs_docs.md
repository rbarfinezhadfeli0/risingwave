# Documentation: rw_iceberg_snapshots.rs

## File Metadata
- **Path:** `src/frontend/src/catalog/system_catalog/rw_catalog/rw_iceberg_snapshots.rs`
- **Type:** .rs
- **Size:** 3536 characters, 94 lines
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

use std::ops::Deref;

use iceberg::table::Table;
use jsonbb::{Value, ValueRef};
use risingwave_common::types::{Fields, JsonbVal, Timestamptz};
use risingwave_connector::WithPropertiesExt;
use risingwave_connector::error::ConnectorResult;
use risingwave_connector::source::ConnectorProperties;
use risingwave_frontend_macro::system_catalog;

use crate::catalog::system_catalog::SysCatalogReaderImpl;
use crate::error::Result;

#[derive(Fields)]
struct RwIcebergSnapshots {
    #[primary_key]
    source_id: i32,
    schema_name: String,
    source_name: String,
    sequence_number: i64,
    snapshot_id: i64,
    timestamp_ms: Option<Timestamptz>,
    manifest_list: String,
    summary: JsonbVal,
}

#[system_catalog(table, "rw_catalog.rw_iceberg_snapshots")]
async fn read(reader: &SysCatalogReaderImpl) -> Result<Vec<RwIcebergSnapshots>> {
    let iceberg_sources = {
        let catalog_reader = reader.catalog_reader.read_guard();
        let schemas = catalog_reader.iter_schemas(&reader.auth_context.database)?;

        let mut iceberg_sources = vec![];
        for schema in schemas {
            for source in schema.iter_source() {
                if source.with_properties.is_iceberg_connector() {
                    iceberg_sources.push((schema.name.clone(), source.deref().clone()))
                }
            }
        }
        iceberg_sources
    };

    let mut result = vec![];
    for (schema_name, source) in iceberg_sources {
        let config = ConnectorProperties::extract(source.with_properties.clone(), false)?;
        if let ConnectorProperties::Iceberg(iceberg_properties) = config {
            let table: Table = iceberg_properties.load_table().await?;

            let snapshots: ConnectorResult<Vec<RwIcebergSnapshots>> = table
                .metadata()
                .snapshots()
                .map(|snapshot| {
                    Ok(RwIcebergSnapshots {
                        source_id: source.id as i32,
                        schema_name: schema_name.clone(),
                        source_name: source.name.clone(),
                        sequence_number: snapshot.sequence_number(),
                        snapshot_id: snapshot.snapshot_id(),
                        timestamp_ms: Timestamptz::from_millis(
                            snapshot.timestamp()?.timestamp_millis(),
                        ),
                        manifest_list: snapshot.manifest_list().to_owned(),
                        summary: Value::object(
                            snapshot
                                .summary()
                                .additional_properties
                                .iter()
                                .map(|(k, v)| (k.as_str(), ValueRef::String(v))),
                        )
                        .into(),
                    })
                })
                .collect();
            result.extend(snapshots?);
        }
    }
    Ok(result)
}

```

## High-Level Overview

This file (`rw_iceberg_snapshots.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 94
- Total characters: 3536
- Identifiers found: 56

### Extracted Identifiers

The following 56 identifiers were extracted from this file:

- `ConnectorProperties`
- `ConnectorResult`
- `Iceberg`
- `JsonbVal`
- `RisingWave`
- `RwIcebergSnapshots`
- `String`
- `SysCatalogReaderImpl`
- `ValueRef`
- `WithPropertiesExt`
- `additional_properties`
- `as_str`
- `auth_context`
- `catalog_reader`
- `clone`
- `collect`
- `deref`
- `derive`
- `extend`
- `extract`
- `for`
- `from_millis`
- `iceberg_properties`
- `iceberg_sources`
- `into`
- `is_iceberg_connector`
- `iter`
- `iter_schemas`
- `iter_source`
- `load_table`
- `manifest_list`
- `map`
- `metadata`
- `object`
- `primary_key`
- `push`
- `read`
- `read_guard`
- `risingwave_common`
- `risingwave_connector`
- `risingwave_frontend_macro`
- `rw_catalog`
- `rw_iceberg_snapshots`
- `schema_name`
- `sequence_number`
- `snapshot_id`
- `snapshots`
- `source_id`
- `source_name`
- `summary`

_(... and 6 more)_

## Code Structure

### Functions/Methods (1 found)

- `read()`

### Types/Classes (1 found)

- `RwIcebergSnapshots`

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
