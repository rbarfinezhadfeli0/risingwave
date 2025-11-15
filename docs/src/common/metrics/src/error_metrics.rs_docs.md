# Documentation: error_metrics.rs

## File Metadata
- **Path:** `src/common/metrics/src/error_metrics.rs`
- **Type:** .rs
- **Size:** 5175 characters, 162 lines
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

use std::collections::HashMap;
use std::sync::{Arc, LazyLock};

use itertools::Itertools;
use parking_lot::Mutex;
use prometheus::Registry;
use prometheus::core::{Collector, Desc};
use prometheus::proto::{Gauge, LabelPair, Metric, MetricFamily};
use rw_iter_util::ZipEqFast;

use crate::monitor::GLOBAL_METRICS_REGISTRY;

pub struct ErrorMetric<const N: usize> {
    payload: Arc<Mutex<HashMap<[String; N], u32>>>,
    desc: Desc,
}

impl<const N: usize> ErrorMetric<N> {
    pub fn new(name: &str, help: &str, label_names: &[&str; N]) -> Self {
        Self {
            payload: Default::default(),
            desc: Desc::new(
                name.to_owned(),
                help.to_owned(),
                label_names.iter().map(|l| l.to_string()).collect_vec(),
                Default::default(),
            )
            .unwrap(),
        }
    }

    pub fn report(&self, labels: [String; N]) {
        let mut m = self.payload.lock();
        let v = m.entry(labels).or_default();
        *v += 1;
    }

    fn collect(&self) -> MetricFamily {
        let mut m = MetricFamily::default();
        m.set_name(self.desc.fq_name.clone());
        m.set_help(self.desc.help.clone());
        m.set_field_type(prometheus::proto::MetricType::GAUGE);

        let payload = self.payload.lock().drain().collect_vec();
        let mut metrics = Vec::with_capacity(payload.len());
        for (labels, count) in payload {
            let mut label_pairs = Vec::with_capacity(self.desc.variable_labels.len());
            for (name, label) in self.desc.variable_labels.iter().zip_eq_fast(labels) {
                let mut label_pair = LabelPair::default();
                label_pair.set_name(name.clone());
                label_pair.set_value(label);
                label_pairs.push(label_pair);
            }

            let mut metric = Metric::new();
            metric.set_label(label_pairs);
            let mut gauge = Gauge::default();
            gauge.set_value(count as f64);
            metric.set_gauge(gauge);
            metrics.push(metric);
        }
        m.set_metric(metrics);
        m
    }
}

pub type ErrorMetricRef<const N: usize> = Arc<ErrorMetric<N>>;

/// Metrics for counting errors in the system.
/// The detailed error messages are not supposed to be stored in the metrics, but in the logs.
///
/// Please avoid adding new error metrics here. Instead, introduce new `error_type` for new errors.
#[derive(Clone)]
pub struct ErrorMetrics {
    pub user_sink_error: ErrorMetricRef<4>,
    pub user_compute_error: ErrorMetricRef<3>,
    pub user_source_error: ErrorMetricRef<4>,
}

impl ErrorMetrics {
    pub fn new() -> Self {
        Self {
            user_sink_error: Arc::new(ErrorMetric::new(
                "user_sink_error",
                "Sink errors in the system, queryable by tags",
                &["error_type", "sink_id", "sink_name", "fragment_id"],
            )),
            user_compute_error: Arc::new(ErrorMetric::new(
                "user_compute_error",
                "Compute errors in the system, queryable by tags",
                &["error_type", "executor_name", "fragment_id"],
            )),
            user_source_error: Arc::new(ErrorMetric::new(
                "user_source_error",
                "Source errors in the system, queryable by tags",
                &["error_type", "source_id", "source_name", "fragment_id"],
            )),
        }
    }

    fn desc(&self) -> Vec<&Desc> {
        vec![
            &self.user_sink_error.desc,
            &self.user_compute_error.desc,
            &self.user_source_error.desc,
        ]
    }

    fn collect(&self) -> Vec<prometheus::proto::MetricFamily> {
        vec![
            self.user_sink_error.collect(),
            self.user_compute_error.collect(),
            self.user_source_error.collect(),
        ]
    }
}

impl Default for ErrorMetrics {
    fn default() -> Self {
        ErrorMetrics::new()
    }
}

pub struct ErrorMetricsCollector {
    metrics: ErrorMetrics,
}

impl Collector for ErrorMetricsCollector {
    fn desc(&self) -> Vec<&Desc> {
        self.metrics.desc()
    }

    fn collect(&self) -> Vec<prometheus::proto::MetricFamily> {
        self.metrics.collect()
    }
}

pub fn monitor_errors(registry: &Registry, metrics: ErrorMetrics) {
    let ec = ErrorMetricsCollector { metrics };
    registry.register(Box::new(ec)).unwrap()
}

pub static GLOBAL_ERROR_METRICS: LazyLock<ErrorMetrics> = LazyLock::new(|| {
    let e = ErrorMetrics::new();
    monitor_errors(&GLOBAL_METRICS_REGISTRY, e.clone());
    e
});

```

## High-Level Overview

This file (`error_metrics.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 162
- Total characters: 5175
- Identifiers found: 59

### Extracted Identifiers

The following 59 identifiers were extracted from this file:

- `ErrorMetric`
- `ErrorMetricRef`
- `ErrorMetrics`
- `ErrorMetricsCollector`
- `HashMap`
- `LabelPair`
- `LazyLock`
- `MetricFamily`
- `MetricType`
- `RisingWave`
- `ZipEqFast`
- `clone`
- `collect`
- `collect_vec`
- `default`
- `derive`
- `desc`
- `drain`
- `entry`
- `error_type`
- `executor_name`
- `for`
- `fq_name`
- `fragment_id`
- `iter`
- `label_names`
- `label_pair`
- `label_pairs`
- `len`
- `lock`
- `map`
- `monitor_errors`
- `new`
- `or_default`
- `parking_lot`
- `push`
- `register`
- `report`
- `rw_iter_util`
- `set_field_type`
- `set_gauge`
- `set_help`
- `set_label`
- `set_metric`
- `set_name`
- `set_value`
- `sink_id`
- `sink_name`
- `source_id`
- `source_name`

_(... and 9 more)_

## Code Structure

### Functions/Methods (10 found)

- `new()`
- `report()`
- `collect()`
- `new()`
- `desc()`
- `collect()`
- `default()`
- `desc()`
- `collect()`
- `monitor_errors()`

### Types/Classes (3 found)

- `ErrorMetric`
- `ErrorMetrics`
- `ErrorMetricsCollector`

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
