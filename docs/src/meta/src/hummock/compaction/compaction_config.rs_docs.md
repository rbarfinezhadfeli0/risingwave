# Documentation: compaction_config.rs

## File Metadata
- **Path:** `src/meta/src/hummock/compaction/compaction_config.rs`
- **Type:** .rs
- **Size:** 9484 characters, 202 lines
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

use risingwave_common::config::CompactionConfig as CompactionConfigOpt;
use risingwave_common::config::default::compaction_config;
use risingwave_pb::hummock::CompactionConfig;
use risingwave_pb::hummock::compaction_config::CompactionMode;

pub struct CompactionConfigBuilder {
    config: CompactionConfig,
}

impl CompactionConfigBuilder {
    pub fn new() -> Self {
        Self {
            config: CompactionConfig {
                max_bytes_for_level_base: compaction_config::max_bytes_for_level_base(),
                max_bytes_for_level_multiplier: compaction_config::max_bytes_for_level_multiplier(),
                max_level: compaction_config::max_level() as u64,
                max_compaction_bytes: compaction_config::max_compaction_bytes(),
                sub_level_max_compaction_bytes: compaction_config::sub_level_max_compaction_bytes(),
                level0_tier_compact_file_number: compaction_config::level0_tier_compact_file_number(
                ),
                target_file_size_base: compaction_config::target_file_size_base(),
                compaction_mode: CompactionMode::Range as i32,
                // support compression setting per level
                // L0/L1 and L2 do not use compression algorithms
                // L3 - L4 use Lz4, else use Zstd
                compression_algorithm: vec![
                    "None".to_owned(),
                    "None".to_owned(),
                    "None".to_owned(),
                    "Lz4".to_owned(),
                    "Lz4".to_owned(),
                    "Zstd".to_owned(),
                    "Zstd".to_owned(),
                ],
                compaction_filter_mask: compaction_config::compaction_filter_mask(),
                max_sub_compaction: compaction_config::max_sub_compaction(),
                max_space_reclaim_bytes: compaction_config::max_space_reclaim_bytes(),
                split_by_state_table: false,
                split_weight_by_vnode: 0,
                level0_stop_write_threshold_sub_level_number:
                    compaction_config::level0_stop_write_threshold_sub_level_number(),
                // This configure variable shall be larger than level0_tier_compact_file_number, and
                // it shall meet the following condition:
                //    level0_max_compact_file_number * target_file_size_base >
                // max_bytes_for_level_base
                level0_max_compact_file_number: compaction_config::level0_max_compact_file_number(),
                level0_sub_level_compact_level_count:
                    compaction_config::level0_sub_level_compact_level_count(),
                level0_overlapping_sub_level_compact_level_count:
                    compaction_config::level0_overlapping_sub_level_compact_level_count(),
                tombstone_reclaim_ratio: compaction_config::tombstone_reclaim_ratio(),
                enable_emergency_picker: compaction_config::enable_emergency_picker(),
                max_l0_compact_level_count: Some(compaction_config::max_l0_compact_level_count()),
                sst_allowed_trivial_move_min_size: Some(
                    compaction_config::sst_allowed_trivial_move_min_size(),
                ),
                disable_auto_group_scheduling: Some(
                    compaction_config::disable_auto_group_scheduling(),
                ),
                max_overlapping_level_size: Some(compaction_config::max_overlapping_level_size()),
                sst_allowed_trivial_move_max_count: Some(
                    compaction_config::sst_allowed_trivial_move_max_count(),
                ),
                emergency_level0_sst_file_count: Some(
                    compaction_config::emergency_level0_sst_file_count(),
                ),
                emergency_level0_sub_level_partition: Some(
                    compaction_config::emergency_level0_sub_level_partition(),
                ),
                level0_stop_write_threshold_max_sst_count: Some(
                    compaction_config::level0_stop_write_threshold_max_sst_count(),
                ),
                level0_stop_write_threshold_max_size: Some(
                    compaction_config::level0_stop_write_threshold_max_size(),
                ),
                enable_optimize_l0_interval_selection: Some(
                    compaction_config::enable_optimize_l0_interval_selection(),
                ),
            },
        }
    }

    pub fn with_config(config: CompactionConfig) -> Self {
        Self { config }
    }

    pub fn with_opt(opt: &CompactionConfigOpt) -> Self {
        Self::new()
            .max_bytes_for_level_base(opt.max_bytes_for_level_base)
            .max_bytes_for_level_multiplier(opt.max_bytes_for_level_multiplier)
            .max_compaction_bytes(opt.max_compaction_bytes)
            .sub_level_max_compaction_bytes(opt.sub_level_max_compaction_bytes)
            .level0_tier_compact_file_number(opt.level0_tier_compact_file_number)
            .target_file_size_base(opt.target_file_size_base)
            .compaction_filter_mask(opt.compaction_filter_mask)
            .max_sub_compaction(opt.max_sub_compaction)
            .level0_stop_write_threshold_sub_level_number(
                opt.level0_stop_write_threshold_sub_level_number,
            )
            .level0_sub_level_compact_level_count(opt.level0_sub_level_compact_level_count)
            .level0_overlapping_sub_level_compact_level_count(
                opt.level0_overlapping_sub_level_compact_level_count,
            )
            .max_space_reclaim_bytes(opt.max_space_reclaim_bytes)
            .level0_max_compact_file_number(opt.level0_max_compact_file_number)
            .tombstone_reclaim_ratio(opt.tombstone_reclaim_ratio)
            .max_level(opt.max_level as u64)
            .sst_allowed_trivial_move_min_size(Some(opt.sst_allowed_trivial_move_min_size))
            .sst_allowed_trivial_move_max_count(Some(opt.sst_allowed_trivial_move_max_count))
            .max_overlapping_level_size(Some(opt.max_overlapping_level_size))
            .emergency_level0_sst_file_count(Some(opt.emergency_level0_sst_file_count))
            .emergency_level0_sub_level_partition(Some(opt.emergency_level0_sub_level_partition))
            .level0_stop_write_threshold_max_sst_count(Some(
                opt.level0_stop_write_threshold_max_sst_count,
            ))
            .level0_stop_write_threshold_max_size(Some(opt.level0_stop_write_threshold_max_size))
            .enable_optimize_l0_interval_selection(Some(opt.enable_optimize_l0_interval_selection))
    }

    pub fn build(self) -> CompactionConfig {
        if let Err(reason) = validate_compaction_config(&self.config) {
            tracing::warn!("Bad compaction config: {}", reason);
        }
        self.config
    }
}

/// Returns Ok if `config` is valid,
/// or the reason why it's invalid.
pub fn validate_compaction_config(config: &CompactionConfig) -> Result<(), String> {
    let sub_level_number_threshold_min = 1;
    if config.level0_stop_write_threshold_sub_level_number < sub_level_number_threshold_min {
        return Err(format!(
            "{} is too small for level0_stop_write_threshold_sub_level_number, expect >= {}",
            config.level0_stop_write_threshold_sub_level_number, sub_level_number_threshold_min
        ));
    }
    Ok(())
}

impl Default for CompactionConfigBuilder {
    fn default() -> Self {
        Self::new()
    }
}

macro_rules! builder_field {
    ($( $name:ident: $type:ty ),* ,) => {
        impl CompactionConfigBuilder {
            $(
                pub fn $name(mut self, v:$type) -> Self {
                    self.config.$name = v;
                    self
                }
            )*
        }
    }
}

builder_field! {
    max_bytes_for_level_base: u64,
    max_bytes_for_level_multiplier: u64,
    max_level: u64,
    max_compaction_bytes: u64,
    sub_level_max_compaction_bytes: u64,
    level0_tier_compact_file_number: u64,
    compaction_mode: i32,
    compression_algorithm: Vec<String>,
    compaction_filter_mask: u32,
    target_file_size_base: u64,
    max_sub_compaction: u32,
    max_space_reclaim_bytes: u64,
    level0_stop_write_threshold_sub_level_number: u64,
    level0_max_compact_file_number: u64,
    level0_sub_level_compact_level_count: u32,
    level0_overlapping_sub_level_compact_level_count: u32,
    tombstone_reclaim_ratio: u32,
    sst_allowed_trivial_move_min_size: Option<u64>,
    sst_allowed_trivial_move_max_count: Option<u32>,
    disable_auto_group_scheduling: Option<bool>,
    max_overlapping_level_size: Option<u64>,
    emergency_level0_sst_file_count: Option<u32>,
    emergency_level0_sub_level_partition: Option<u32>,
    level0_stop_write_threshold_max_sst_count: Option<u32>,
    level0_stop_write_threshold_max_size: Option<u64>,
    enable_optimize_l0_interval_selection: Option<bool>,
}

```

## High-Level Overview

This file (`compaction_config.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 202
- Total characters: 9484
- Identifiers found: 51

### Extracted Identifiers

The following 51 identifiers were extracted from this file:

- `CompactionConfig`
- `CompactionConfigBuilder`
- `CompactionConfigOpt`
- `CompactionMode`
- `Err`
- `RisingWave`
- `Some`
- `build`
- `builder_field`
- `compaction_config`
- `compaction_filter_mask`
- `compaction_mode`
- `compression_algorithm`
- `default`
- `disable_auto_group_scheduling`
- `emergency_level0_sst_file_count`
- `emergency_level0_sub_level_partition`
- `enable_emergency_picker`
- `enable_optimize_l0_interval_selection`
- `level0_max_compact_file_number`
- `level0_overlapping_sub_level_compact_level_count`
- `level0_stop_write_threshold_max_size`
- `level0_stop_write_threshold_max_sst_count`
- `level0_stop_write_threshold_sub_level_number`
- `level0_sub_level_compact_level_count`
- `level0_tier_compact_file_number`
- `macro_rules`
- `max_bytes_for_level_base`
- `max_bytes_for_level_multiplier`
- `max_compaction_bytes`
- `max_l0_compact_level_count`
- `max_level`
- `max_overlapping_level_size`
- `max_space_reclaim_bytes`
- `max_sub_compaction`
- `name`
- `new`
- `risingwave_common`
- `risingwave_pb`
- `split_by_state_table`
- `split_weight_by_vnode`
- `sst_allowed_trivial_move_max_count`
- `sst_allowed_trivial_move_min_size`
- `sub_level_max_compaction_bytes`
- `sub_level_number_threshold_min`
- `target_file_size_base`
- `to_owned`
- `tombstone_reclaim_ratio`
- `validate_compaction_config`
- `with_config`

_(... and 1 more)_

## Code Structure

### Functions/Methods (6 found)

- `new()`
- `with_config()`
- `with_opt()`
- `build()`
- `validate_compaction_config()`
- `default()`

### Types/Classes (1 found)

- `CompactionConfigBuilder`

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
