# Documentation: relabeled_metric.rs

## File Metadata
- **Path:** `src/common/metrics/src/relabeled_metric.rs`
- **Type:** .rs
- **Size:** 6406 characters, 184 lines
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

use prometheus::core::{Collector, MetricVec, MetricVecBuilder};
use prometheus::{HistogramVec, IntCounterVec};

use crate::{
    LabelGuardedHistogramVec, LabelGuardedIntCounterVec, LabelGuardedIntGaugeVec,
    LabelGuardedMetric, LabelGuardedMetricVec, MetricLevel,
};

/// For all `Relabeled*Vec` below,
/// - when `metric_level` <= `relabel_threshold`, they behave exactly the same as their inner
///   metric.
/// - when `metric_level` > `relabel_threshold`, the first `relabel_num` labels are rewrite to "" when
///   calling `with_label_values`. That's means the metric vec is aggregated into a single metric.
///
/// These wrapper classes add a `metric_level` field to corresponding metric.
/// We could have use one single struct to represent all `MetricVec<T: MetricVecBuilder>`, rather
/// than specializing them one by one. However, that's undoable because prometheus crate doesn't
/// export `MetricVecBuilder` implementation like `HistogramVecBuilder`.
///
/// ## Note
///
/// CAUTION! Relabelling might cause expected result!
///
/// For counters (including histogram because it uses counters internally), it's usually natural
/// to sum up the count from multiple labels.
///
/// For the rest (such as Gauge), the semantics becomes "any/last of the recorded value". Please be
/// cautious.
#[derive(Clone, Debug)]
pub struct RelabeledMetricVec<M> {
    relabel_threshold: MetricLevel,
    metric_level: MetricLevel,
    metric: M,

    /// The first `relabel_num` labels will be relabeled to empty string
    ///
    /// For example, if `relabel_num` is 1, and the input labels are `["actor_id",
    /// "fragment_id", "table_id"]`, when threshold is reached, the label values will be
    /// `["", "<original_fragment_id>", "<original_table_id>"]`.
    relabel_num: usize,
}

impl<M> RelabeledMetricVec<M> {
    pub fn with_metric_level(
        metric_level: MetricLevel,
        metric: M,
        relabel_threshold: MetricLevel,
    ) -> Self {
        Self {
            relabel_threshold,
            metric_level,
            metric,
            relabel_num: usize::MAX,
        }
    }

    pub fn with_metric_level_relabel_n(
        metric_level: MetricLevel,
        metric: M,
        relabel_threshold: MetricLevel,
        relabel_num: usize,
    ) -> Self {
        Self {
            relabel_threshold,
            metric_level,
            metric,
            relabel_num,
        }
    }
}

#[easy_ext::ext(MetricVecRelabelExt)]
impl<M> M
where
    M: Sized,
{
    /// Equivalent to [`RelabeledMetricVec::with_metric_level`].
    pub fn relabel(
        self,
        metric_level: MetricLevel,
        relabel_threshold: MetricLevel,
    ) -> RelabeledMetricVec<M> {
        RelabeledMetricVec::with_metric_level(metric_level, self, relabel_threshold)
    }

    /// Equivalent to [`RelabeledMetricVec::with_metric_level_relabel_n`].
    pub fn relabel_n(
        self,
        metric_level: MetricLevel,
        relabel_threshold: MetricLevel,
        relabel_num: usize,
    ) -> RelabeledMetricVec<M> {
        RelabeledMetricVec::with_metric_level_relabel_n(
            metric_level,
            self,
            relabel_threshold,
            relabel_num,
        )
    }

    /// Equivalent to [`RelabeledMetricVec::with_metric_level_relabel_n`] with `metric_level` set to
    /// `MetricLevel::Debug` and `relabel_num` set to 1.
    pub fn relabel_debug_1(self, relabel_threshold: MetricLevel) -> RelabeledMetricVec<M> {
        RelabeledMetricVec::with_metric_level_relabel_n(
            MetricLevel::Debug,
            self,
            relabel_threshold,
            1,
        )
    }
}

impl<T: MetricVecBuilder> RelabeledMetricVec<MetricVec<T>> {
    pub fn with_label_values<V: AsRef<str> + std::fmt::Debug>(&self, vals: &[V]) -> T::M {
        if self.metric_level > self.relabel_threshold {
            // relabel first n labels to empty string
            let mut relabeled_vals = vals
                .iter()
                .map(|v| v.as_ref().to_owned())
                .collect::<Vec<_>>();
            for label in relabeled_vals.iter_mut().take(self.relabel_num) {
                *label = String::new();
            }
            return self.metric.with_label_values(&relabeled_vals);
        }
        self.metric.with_label_values(vals)
    }
}

impl<T: MetricVecBuilder> RelabeledMetricVec<LabelGuardedMetricVec<T>> {
    pub fn with_guarded_label_values<V: AsRef<str> + std::fmt::Debug>(
        &self,
        vals: &[V],
    ) -> LabelGuardedMetric<T::M> {
        if self.metric_level > self.relabel_threshold {
            // relabel first n labels to empty string
            let mut relabeled_vals = vals
                .iter()
                .map(|v| v.as_ref().to_owned())
                .collect::<Vec<_>>();
            for label in relabeled_vals.iter_mut().take(self.relabel_num) {
                *label = String::new();
            }
            return self.metric.with_guarded_label_values(&relabeled_vals);
        }
        self.metric.with_guarded_label_values(vals)
    }
}

impl<T: Collector> Collector for RelabeledMetricVec<T> {
    fn desc(&self) -> Vec<&prometheus::core::Desc> {
        self.metric.desc()
    }

    fn collect(&self) -> Vec<prometheus::proto::MetricFamily> {
        self.metric.collect()
    }
}

pub type RelabeledCounterVec = RelabeledMetricVec<IntCounterVec>;
pub type RelabeledHistogramVec = RelabeledMetricVec<HistogramVec>;

pub type RelabeledGuardedHistogramVec = RelabeledMetricVec<LabelGuardedHistogramVec>;
pub type RelabeledGuardedIntCounterVec = RelabeledMetricVec<LabelGuardedIntCounterVec>;

/// CAUTION! Relabelling a Gauge might cause expected result!
///
/// See [`RelabeledMetricVec`] for details.
pub type RelabeledGuardedIntGaugeVec = RelabeledMetricVec<LabelGuardedIntGaugeVec>;

```

## High-Level Overview

This file (`relabeled_metric.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 184
- Total characters: 6406
- Identifiers found: 51

### Extracted Identifiers

The following 51 identifiers were extracted from this file:

- `AsRef`
- `HistogramVec`
- `HistogramVecBuilder`
- `IntCounterVec`
- `LabelGuardedHistogramVec`
- `LabelGuardedIntCounterVec`
- `LabelGuardedIntGaugeVec`
- `LabelGuardedMetric`
- `LabelGuardedMetricVec`
- `MetricFamily`
- `MetricLevel`
- `MetricVec`
- `MetricVecBuilder`
- `MetricVecRelabelExt`
- `RelabeledCounterVec`
- `RelabeledGuardedHistogramVec`
- `RelabeledGuardedIntCounterVec`
- `RelabeledGuardedIntGaugeVec`
- `RelabeledHistogramVec`
- `RelabeledMetricVec`
- `RisingWave`
- `actor_id`
- `as_ref`
- `collect`
- `counters`
- `derive`
- `desc`
- `easy_ext`
- `ext`
- `fragment_id`
- `iter`
- `iter_mut`
- `map`
- `metric_level`
- `new`
- `original_fragment_id`
- `original_table_id`
- `relabel`
- `relabel_debug_1`
- `relabel_n`
- `relabel_num`
- `relabel_threshold`
- `relabeled_vals`
- `rest`
- `table_id`
- `take`
- `to_owned`
- `with_guarded_label_values`
- `with_label_values`
- `with_metric_level`

_(... and 1 more)_

## Code Structure

### Functions/Methods (9 found)

- `with_metric_level()`
- `with_metric_level_relabel_n()`
- `relabel()`
- `relabel_n()`
- `relabel_debug_1()`
- `with_label_values()`
- `with_guarded_label_values()`
- `desc()`
- `collect()`

### Types/Classes (2 found)

- `to`
- `RelabeledMetricVec`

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
