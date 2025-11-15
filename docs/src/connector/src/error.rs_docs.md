# Documentation: error.rs

## File Metadata
- **Path:** `src/connector/src/error.rs`
- **Type:** .rs
- **Size:** 3907 characters, 103 lines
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

use std::sync::Arc;

use risingwave_common::array::ArrayError;
use risingwave_common::error::def_anyhow_newtype;
use risingwave_pb::PbFieldNotFound;
use risingwave_rpc_client::error::RpcError;

use crate::enforce_secret::EnforceSecretError;
use crate::parser::AccessError;
use crate::schema::InvalidOptionError;
use crate::schema::schema_registry::{ConcurrentRequestError, WireFormatError};
use crate::sink::SinkError;
use crate::source::mqtt::MqttError;
use crate::source::nats::NatsJetStreamError;

def_anyhow_newtype! {
    pub ConnectorError,

    // Common errors
    std::io::Error => transparent,
    Arc<ConnectorError> => transparent,

    // Fine-grained connector errors
    AccessError => transparent,
    WireFormatError => transparent,
    ConcurrentRequestError => transparent,
    InvalidOptionError => transparent,
    SinkError => transparent,
    PbFieldNotFound => transparent,

    // TODO(error-handling): Remove implicit contexts below and specify ad-hoc context for each conversion.

    // Parsing errors
    url::ParseError => "failed to parse url",
    serde_json::Error => "failed to parse json",
    csv::Error => "failed to parse csv",

    uuid::Error => transparent, // believed to be self-explanatory

    // Connector errors
    opendal::Error => transparent, // believed to be self-explanatory
    parquet::errors::ParquetError => transparent,
    ArrayError => "Array error",
    sqlx::Error => transparent, // believed to be self-explanatory
    mysql_async::Error => "MySQL error",
    tokio_postgres::Error => "Postgres error",
    tiberius::error::Error => "Sql Server error",
    apache_avro::Error => "Avro error",
    rdkafka::error::KafkaError => "Kafka error",
    pulsar::Error => "Pulsar error",

    async_nats::jetstream::consumer::StreamError => "Nats error",
    async_nats::jetstream::consumer::pull::MessagesError => "Nats error",
    async_nats::jetstream::context::CreateStreamError => "Nats error",
    async_nats::jetstream::stream::ConsumerError => "Nats error",
    async_nats::error::Error<async_nats::jetstream::context::RequestErrorKind> => "Nats error",
    NatsJetStreamError => "Nats error",

    risingwave_common::error::IcebergError => "IcebergV2 error",
    redis::RedisError => "Redis error",
    risingwave_common::array::arrow::arrow_schema_iceberg::ArrowError => "Arrow error",
    google_cloud_pubsub::client::google_cloud_auth::error::Error => "Google Cloud error",
    rumqttc::tokio_rustls::rustls::Error => "TLS error",
    rumqttc::v5::ClientError => "MQTT SDK error",
    rumqttc::v5::OptionError => "MQTT Option error",
    rumqttc::v5::ConnectionError => "MQTT Connection error",
    MqttError => "MQTT Source error",
    mongodb::error::Error => "Mongodb error",

    openssl::error::ErrorStack => "OpenSSL error",
    risingwave_common::secret::SecretError => "Secret error",
    EnforceSecretError => transparent,
}

pub type ConnectorResult<T, E = ConnectorError> = std::result::Result<T, E>;

impl From<ConnectorError> for RpcError {
    fn from(value: ConnectorError) -> Self {
        RpcError::Internal(value.0)
    }
}

#[expect(clippy::disallowed_types)]
impl From<iceberg::Error> for ConnectorError {
    fn from(value: iceberg::Error) -> Self {
        risingwave_common::error::IcebergError::from(value).into()
    }
}

```

## High-Level Overview

This file (`error.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 103
- Total characters: 3907
- Identifiers found: 51

### Extracted Identifiers

The following 51 identifiers were extracted from this file:

- `AccessError`
- `ArrayError`
- `ArrowError`
- `ClientError`
- `ConcurrentRequestError`
- `ConnectionError`
- `ConnectorError`
- `ConnectorResult`
- `ConsumerError`
- `CreateStreamError`
- `EnforceSecretError`
- `ErrorStack`
- `IcebergError`
- `Internal`
- `InvalidOptionError`
- `KafkaError`
- `MessagesError`
- `MqttError`
- `NatsJetStreamError`
- `OptionError`
- `ParquetError`
- `ParseError`
- `PbFieldNotFound`
- `RedisError`
- `RequestErrorKind`
- `RisingWave`
- `RpcError`
- `SecretError`
- `SinkError`
- `StreamError`
- `TODO`
- `WireFormatError`
- `apache_avro`
- `arrow_schema_iceberg`
- `async_nats`
- `def_anyhow_newtype`
- `disallowed_types`
- `enforce_secret`
- `expect`
- `from`
- `google_cloud_auth`
- `google_cloud_pubsub`
- `into`
- `mysql_async`
- `risingwave_common`
- `risingwave_pb`
- `risingwave_rpc_client`
- `schema_registry`
- `serde_json`
- `tokio_postgres`

_(... and 1 more)_

## Code Structure

### Functions/Methods (2 found)

- `from()`
- `from()`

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
