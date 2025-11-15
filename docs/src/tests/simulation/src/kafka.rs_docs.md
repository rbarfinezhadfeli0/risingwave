# Documentation: kafka.rs

## File Metadata
- **Path:** `src/tests/simulation/src/kafka.rs`
- **Type:** .rs
- **Size:** 4512 characters, 123 lines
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
use std::time::SystemTime;

use itertools::Either;
use rdkafka::ClientConfig;
use rdkafka::admin::{AdminClient, AdminOptions, NewTopic, TopicReplication};
use rdkafka::error::{KafkaError, RDKafkaErrorCode};
use rdkafka::producer::{BaseProducer, BaseRecord, Producer};

/// Create a kafka topic
pub async fn create_topics(broker_addr: &str, topics: HashMap<String, i32>) {
    let admin = ClientConfig::new()
        .set("bootstrap.servers", broker_addr)
        .create::<AdminClient<_>>()
        .await
        .expect("failed to create kafka admin client");

    for (topic, partition) in topics {
        println!("creating topic {}", topic);
        admin
            .create_topics(
                &[NewTopic::new(
                    topic.as_str(),
                    partition,
                    TopicReplication::Fixed(1),
                )],
                &AdminOptions::default(),
            )
            .await
            .expect("failed to create topic");
    }
}

/// Create a kafka producer for the topics and data in `datadir`.
pub async fn producer(broker_addr: &str, datadir: String) {
    /// Delimiter for key and value in a line.
    /// equal to `kafkacat -K ^`
    const KEY_DELIMITER: u8 = b'^';

    let admin = ClientConfig::new()
        .set("bootstrap.servers", broker_addr)
        .create::<AdminClient<_>>()
        .await
        .expect("failed to create kafka admin client");

    let producer = ClientConfig::new()
        .set("bootstrap.servers", broker_addr)
        .create::<BaseProducer>()
        .await
        .expect("failed to create kafka producer");

    for file in std::fs::read_dir(datadir).unwrap() {
        let file = file.unwrap();
        let name = file.file_name().into_string().unwrap();
        let Some((topic, partitions)) = name.split_once('.') else {
            tracing::warn!("ignore file: {name:?}. expected format \"topic.partitions\"");
            continue;
        };
        admin
            .create_topics(
                &[NewTopic::new(
                    topic,
                    partitions.parse().unwrap(),
                    TopicReplication::Fixed(1),
                )],
                &AdminOptions::default(),
            )
            .await
            .expect("failed to create topic");

        let content = std::fs::read(file.path()).unwrap();
        let msgs = if topic.ends_with("bin") {
            // binary message data, a file is a message
            Either::Left(std::iter::once((None, content.as_slice())))
        } else {
            // text message data, a line is a message
            Either::Right(
                content
                    .split(|&b| b == b'\n')
                    .filter(|line| !line.is_empty())
                    .map(|line| match line.iter().position(|&b| b == KEY_DELIMITER) {
                        Some(pos) => (Some(&line[..pos]), &line[pos + 1..]),
                        None => (None, line),
                    }),
            )
        };
        for (key, payload) in msgs {
            loop {
                let ts = SystemTime::now()
                    .duration_since(SystemTime::UNIX_EPOCH)
                    .unwrap()
                    .as_millis() as i64;
                let mut record = BaseRecord::to(topic).payload(payload).timestamp(ts);
                if let Some(key) = key {
                    record = record.key(key);
                }
                match producer.send(record) {
                    Ok(_) => break,
                    Err((KafkaError::MessageProduction(RDKafkaErrorCode::QueueFull), _)) => {
                        producer.flush(None).await.expect("failed to flush");
                    }
                    Err((e, _)) => panic!("failed to send message: {}", e),
                }
            }
        }
        producer.flush(None).await.expect("failed to flush");
    }
}

```

## High-Level Overview

This file (`kafka.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 123
- Total characters: 4512
- Identifiers found: 52

### Extracted Identifiers

The following 52 identifiers were extracted from this file:

- `AdminClient`
- `AdminOptions`
- `BaseProducer`
- `BaseRecord`
- `ClientConfig`
- `Err`
- `Fixed`
- `HashMap`
- `KafkaError`
- `Left`
- `MessageProduction`
- `NewTopic`
- `QueueFull`
- `Right`
- `RisingWave`
- `Some`
- `SystemTime`
- `TopicReplication`
- `as_millis`
- `as_slice`
- `as_str`
- `broker_addr`
- `create_topics`
- `default`
- `duration_since`
- `ends_with`
- `expect`
- `file_name`
- `filter`
- `flush`
- `for`
- `into_string`
- `is_empty`
- `iter`
- `key`
- `map`
- `new`
- `now`
- `once`
- `parse`
- `path`
- `payload`
- `position`
- `producer`
- `read`
- `read_dir`
- `send`
- `set`
- `split`
- `split_once`

_(... and 2 more)_

## Code Structure

### Functions/Methods (2 found)

- `create_topics()`
- `producer()`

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
