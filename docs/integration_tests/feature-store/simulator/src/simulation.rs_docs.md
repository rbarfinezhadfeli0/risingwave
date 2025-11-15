# Documentation: simulation.rs

## File Metadata
- **Path:** `integration_tests/feature-store/simulator/src/simulation.rs`
- **Type:** .rs
- **Size:** 3807 characters, 118 lines
- **Language:** RS

## Original Source

```rs
use std::ops::DerefMut;
use std::sync::Arc;
use std::thread::sleep;
use std::time::Duration;

use futures::future::join_all;
use rand::Rng;
use tokio::sync::Mutex;
use tonic::transport::Channel;

use crate::server_pb::server_client::ServerClient;
use crate::server_pb::StartTrainingRequest;
use crate::{entities, entities_taxi};

fn get_delay_mills(delay_val: f64) -> u64 {
    let turbulence = rand::thread_rng().gen_range((delay_val * 0.6)..(delay_val * 1.1));
    (turbulence * 10000.0) as u64
}

pub async fn main_loop(simulator_type: String) {
    let client = Arc::new(Mutex::new(
        ServerClient::connect("https://localhost:2666")
            .await
            .expect("failed to connect to feature store server"),
    ));
    println!("Connected to server");
    match simulator_type.as_str() {
        "taxi" => mock_taxi(client).await,
        "mfa" => mock_user_mfa(client).await,
        _ => panic!("Only taxi and mfa"),
    }
}

async fn mock_taxi(client: Arc<Mutex<ServerClient<Channel>>>) {
    let (offline_features, online_features) = entities_taxi::parse_taxi_metadata();
    println!("Write training data len is {:?}", offline_features.len());
    let mut threads = vec![];
    for fea in offline_features {
        let client_mutex = client.clone();
        let handle = tokio::spawn(async move {
            fea.mock_act(client_mutex.lock().await.deref_mut())
                .await
                .unwrap();
        });
        threads.push(handle);
    }
    join_all(threads).await;

    println!("Start training");

    sleep(Duration::from_millis(1000));

    client
        .lock()
        .await
        .deref_mut()
        .start_training(StartTrainingRequest {})
        .await
        .unwrap();

    println!("Offline feature has been written to written in kafka");
    let mut threads = vec![];
    for fea in online_features {
        let client_mutex = client.clone();
        let handle = tokio::spawn(async move {
            fea.mock_act(client_mutex.lock().await.deref_mut())
                .await
                .unwrap();
            println!(
                "write online feature, DOLocationID is {:?}",
                fea.dolocation_id
            );
            tokio::time::sleep(Duration::from_millis(1000)).await;
            let fare_amount = fea
                .mock_get_amount(client_mutex.lock().await.deref_mut())
                .await;
            println!(
                "DOLocationID is {:?} fare amount: predicted results {:?} , real results {:?}",
                fea.dolocation_id, fare_amount, fea.fare_amount
            );
        });
        threads.push(handle);
    }
    join_all(threads).await;
}

#[allow(dead_code)]
async fn mock_user_mfa(client: Arc<Mutex<ServerClient<Channel>>>) {
    let users = entities::parse_user_metadata().unwrap();
    let mut threads = vec![];
    for user in users {
        let client_mutex = client.clone();
        let handle = tokio::spawn(async move {
            loop {
                sleep(Duration::from_millis(get_delay_mills(
                    1.0 / user.activeness,
                )));
                let history = user
                    .mock_act(client_mutex.lock().await.deref_mut())
                    .await
                    .unwrap();
                println!(
                    "fire action success: {}",
                    serde_json::to_string(&history).unwrap()
                );

                sleep(Duration::from_millis(200));
                let (count, sum) = user
                    .mock_get_feature(client_mutex.lock().await.deref_mut())
                    .await;
                println!("userid {} , count: {:?} sum {:?}", user.userid, count, sum);
            }
        });
        threads.push(handle);
    }
    join_all(threads).await;
}

```

## High-Level Overview

This file (`simulation.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 118
- Total characters: 3807
- Identifiers found: 44

### Extracted Identifiers

The following 44 identifiers were extracted from this file:

- `DerefMut`
- `ServerClient`
- `StartTrainingRequest`
- `allow`
- `as_str`
- `client_mutex`
- `clone`
- `connect`
- `dead_code`
- `delay_val`
- `deref_mut`
- `dolocation_id`
- `entities_taxi`
- `expect`
- `fare_amount`
- `from_millis`
- `gen_range`
- `get_delay_mills`
- `join_all`
- `len`
- `let`
- `lock`
- `main_loop`
- `mock_act`
- `mock_get_amount`
- `mock_get_feature`
- `mock_taxi`
- `mock_user_mfa`
- `new`
- `offline_features`
- `online_features`
- `parse_taxi_metadata`
- `parse_user_metadata`
- `push`
- `serde_json`
- `server_client`
- `server_pb`
- `simulator_type`
- `sleep`
- `spawn`
- `start_training`
- `thread_rng`
- `to_string`
- `unwrap`

## Code Structure

### Functions/Methods (4 found)

- `get_delay_mills()`
- `main_loop()`
- `mock_taxi()`
- `mock_user_mfa()`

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
