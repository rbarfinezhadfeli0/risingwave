# Documentation: sink.rs

## File Metadata
- **Path:** `src/tests/simulation/tests/integration_tests/scale/sink.rs`
- **Type:** .rs
- **Size:** 9042 characters, 279 lines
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
use std::time::Duration;

use anyhow::Result;
use futures::StreamExt;
use itertools::Itertools;
use rand::prelude::SliceRandom;
use rand::rng as thread_rng;
use rdkafka::consumer::{Consumer, StreamConsumer};
use rdkafka::error::KafkaResult;
use rdkafka::message::BorrowedMessage;
use rdkafka::{ClientConfig, Message, TopicPartitionList};
use risingwave_simulation::cluster::{Cluster, Configuration};
use risingwave_simulation::ctl_ext::predicate::{identity_contains, no_identity_contains};
use tokio::time;

const ROOT_TABLE_CREATE: &str = "create table t (v1 int) append only;";
const APPEND_ONLY_SINK_CREATE: &str = "create sink s1 from t with (connector='kafka', properties.bootstrap.server='192.168.11.1:29092', topic='t_sink_append_only', type='append-only');";
const MV_CREATE: &str = "create materialized view m as select count(*) from t;";
const DEBEZIUM_SINK_CREATE: &str = "create sink s2 from m with (connector='kafka', properties.bootstrap.server='192.168.11.1:29092', topic='t_sink_debezium', type='debezium');";

const APPEND_ONLY_TOPIC: &str = "t_sink_append_only";
const DEBEZIUM_TOPIC: &str = "t_sink_debezium";

use risingwave_common::hash::WorkerSlotId;
use serde_derive::{Deserialize, Serialize};

#[derive(Default, Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct AppendOnlyPayload {
    pub v1: i64,
}

#[derive(Default, Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct DebeziumPayload {
    pub payload: Payload,
}

#[derive(Default, Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Payload {
    pub after: Option<After>,
    pub before: Option<Before>,
    pub op: String,
    #[serde(rename = "ts_ms")]
    pub ts_ms: i64,
}

#[derive(Default, Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct After {
    pub count: i64,
}

#[derive(Default, Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Before {
    pub count: i64,
}

#[tokio::test]
#[ignore] // https://github.com/risingwavelabs/risingwave/issues/12003
async fn test_sink_append_only() -> Result<()> {
    let mut cluster = Cluster::start(Configuration::for_scale()).await?;

    let mut topics = HashMap::new();
    topics.insert(APPEND_ONLY_TOPIC.to_owned(), 3);
    cluster.create_kafka_topics(topics);

    time::sleep(Duration::from_secs(10)).await;

    cluster.run(ROOT_TABLE_CREATE).await?;
    cluster.run(APPEND_ONLY_SINK_CREATE).await?;

    let consumer: StreamConsumer<_> = cluster
        .run_on_client(async move {
            let consumer = ClientConfig::new()
                .set("bootstrap.servers", "192.168.11.1:29092")
                .set("group.id", "id")
                .create::<StreamConsumer<_>>()
                .await
                .expect("failed to create kafka consumer client");

            let mut tpl = TopicPartitionList::new();

            for i in 0..3 {
                tpl.add_partition(APPEND_ONLY_TOPIC, i);
            }

            consumer.assign(&tpl).unwrap();
            consumer
        })
        .await;

    let mut stream = consumer.stream();

    let materialize_fragment = cluster
        .locate_one_fragment([
            identity_contains("materialize"),
            no_identity_contains("simpleAgg"),
        ])
        .await?;

    let workers = materialize_fragment
        .all_worker_count()
        .into_keys()
        .collect_vec();

    check_kafka_after_insert(&mut cluster, &mut stream, &[1, 2, 3]).await?;
    cluster
        .reschedule(materialize_fragment.reschedule(
            [
                WorkerSlotId::new(workers[0], 1),
                WorkerSlotId::new(workers[1], 0),
                WorkerSlotId::new(workers[1], 1),
                WorkerSlotId::new(workers[2], 0),
                WorkerSlotId::new(workers[2], 1),
            ],
            [],
        ))
        .await?;

    check_kafka_after_insert(&mut cluster, &mut stream, &[4, 5, 6]).await?;
    cluster
        .reschedule(materialize_fragment.reschedule(
            [],
            [
                WorkerSlotId::new(workers[0], 1),
                WorkerSlotId::new(workers[1], 0),
                WorkerSlotId::new(workers[1], 1),
                WorkerSlotId::new(workers[2], 0),
                WorkerSlotId::new(workers[2], 1),
            ],
        ))
        .await?;

    check_kafka_after_insert(&mut cluster, &mut stream, &[7, 8, 9]).await?;

    Ok(())
}

#[tokio::test]
#[ignore] // https://github.com/risingwavelabs/risingwave/issues/12003
async fn test_sink_debezium() -> Result<()> {
    let mut cluster = Cluster::start(Configuration::for_scale()).await?;

    let mut topics = HashMap::new();
    topics.insert(DEBEZIUM_TOPIC.to_owned(), 3);
    cluster.create_kafka_topics(topics);

    time::sleep(Duration::from_secs(10)).await;

    cluster.run(ROOT_TABLE_CREATE).await?;
    cluster.run(MV_CREATE).await?;
    cluster.run(DEBEZIUM_SINK_CREATE).await?;

    let consumer: StreamConsumer<_> = cluster
        .run_on_client(async move {
            let consumer = ClientConfig::new()
                .set("bootstrap.servers", "192.168.11.1:29092")
                .set("group.id", "id")
                .create::<StreamConsumer<_>>()
                .await
                .expect("failed to create kafka consumer client");

            let mut tpl = TopicPartitionList::new();

            for i in 0..3 {
                tpl.add_partition(DEBEZIUM_TOPIC, i);
            }

            consumer.assign(&tpl).unwrap();
            consumer
        })
        .await;

    let mut stream = consumer.stream();

    let materialize_fragment = cluster
        .locate_one_fragment([
            identity_contains("materialize"),
            identity_contains("simpleAgg"),
        ])
        .await?;

    let mut all_worker_slots = materialize_fragment
        .all_worker_slots()
        .into_iter()
        .collect_vec();
    let used_worker_slots = materialize_fragment.used_worker_slots();

    assert_eq!(used_worker_slots.len(), 1);

    all_worker_slots.shuffle(&mut thread_rng());

    let mut target_worker_slots = all_worker_slots
        .into_iter()
        .filter(|worker_slot| !used_worker_slots.contains(worker_slot));

    check_kafka_after_insert(&mut cluster, &mut stream, &[1, 2, 3]).await?;

    let source_slot = used_worker_slots.iter().next().cloned().unwrap();
    let target_slot = target_worker_slots.next().unwrap();
    cluster
        .reschedule(materialize_fragment.reschedule([source_slot], [target_slot]))
        .await?;
    check_kafka_after_insert(&mut cluster, &mut stream, &[4, 5, 6]).await?;

    let source_slot = target_slot;
    let target_slot = target_worker_slots.next().unwrap();

    cluster
        .reschedule(materialize_fragment.reschedule([source_slot], [target_slot]))
        .await?;
    check_kafka_after_insert(&mut cluster, &mut stream, &[7, 8, 9]).await?;

    Ok(())
}

fn check_payload(msg: &BorrowedMessage<'_>, payload: &[u8], i: i64) {
    match msg.topic() {
        APPEND_ONLY_TOPIC => {
            let data: AppendOnlyPayload = serde_json::from_slice(payload).unwrap();
            assert_eq!(data.v1, i);
        }
        DEBEZIUM_TOPIC => {
            let data: DebeziumPayload = serde_json::from_slice(payload).unwrap();

            if i == 1 {
                assert_eq!(data.payload.op, "c".to_owned());
                assert!(data.payload.before.is_none());
            } else {
                assert_eq!(data.payload.op, "u".to_owned());
                let before = data.payload.before.as_ref().unwrap();
                assert_eq!(before.count, i - 1);
            }

            let after = data.payload.after.as_ref().unwrap();
            assert_eq!(after.count, i);
        }
        _ => unreachable!(),
    }
}

async fn check_kafka_after_insert(
    cluster: &mut Cluster,
    stream: &mut (impl futures::Stream<Item = KafkaResult<BorrowedMessage<'_>>> + Unpin),
    input: &[i64],
) -> Result<()> {
    for i in input {
        cluster
            .run(&format!("insert into t values ({});", i))
            .await?;
        cluster.run("flush;").await?;

        let msg = stream.next().await.unwrap().unwrap();
        let payload = msg.payload().unwrap();

        check_payload(&msg, payload, *i);
    }

    Ok(())
}

```

## High-Level Overview

This file (`sink.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 279
- Total characters: 9042
- Identifiers found: 80

### Extracted Identifiers

The following 80 identifiers were extracted from this file:

- `After`
- `AppendOnlyPayload`
- `Before`
- `BorrowedMessage`
- `ClientConfig`
- `DebeziumPayload`
- `HashMap`
- `KafkaResult`
- `PartialEq`
- `Payload`
- `RisingWave`
- `SliceRandom`
- `StreamConsumer`
- `StreamExt`
- `TopicPartitionList`
- `WorkerSlotId`
- `add_partition`
- `all_worker_count`
- `all_worker_slots`
- `as_ref`
- `assert_eq`
- `assign`
- `check_kafka_after_insert`
- `check_payload`
- `cloned`
- `collect_vec`
- `contains`
- `count`
- `create_kafka_topics`
- `ctl_ext`
- `derive`
- `expect`
- `filter`
- `for_scale`
- `from_secs`
- `from_slice`
- `identity_contains`
- `insert`
- `into_iter`
- `into_keys`
- `is_none`
- `iter`
- `len`
- `locate_one_fragment`
- `materialize_fragment`
- `mut`
- `new`
- `next`
- `no_identity_contains`
- `payload`

_(... and 30 more)_

## Code Structure

### Functions/Methods (4 found)

- `test_sink_append_only()`
- `test_sink_debezium()`
- `check_payload()`
- `check_kafka_after_insert()`

### Types/Classes (5 found)

- `AppendOnlyPayload`
- `DebeziumPayload`
- `Payload`
- `After`
- `Before`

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
