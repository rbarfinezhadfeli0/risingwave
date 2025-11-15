# Documentation: DbzCdcEngine.java

## File Metadata
- **Path:** `java/connector-node/risingwave-connector-service/src/main/java/com/risingwave/connector/source/core/DbzCdcEngine.java`
- **Type:** .java
- **Size:** 3008 characters, 86 lines
- **Language:** JAVA

## Original Source

```java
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

package com.risingwave.connector.source.core;

import static io.debezium.config.CommonConnectorConfig.TOPIC_PREFIX;
import static io.debezium.schema.AbstractTopicNamingStrategy.*;

import com.risingwave.connector.api.source.SourceTypeE;
import com.risingwave.proto.ConnectorServiceProto;
import io.debezium.embedded.Connect;
import io.debezium.engine.DebeziumEngine;
import java.util.Properties;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;

public class DbzCdcEngine implements Runnable {
    static final int DEFAULT_QUEUE_CAPACITY = 16;

    private final DebeziumEngine<?> engine;
    private final DbzChangeEventConsumer changeEventConsumer;
    private final long id;

    /** If config is not valid will throw exceptions */
    public DbzCdcEngine(
            SourceTypeE connector,
            long sourceId,
            Properties config,
            DebeziumEngine.CompletionCallback completionCallback) {
        var heartbeatTopicPrefix = config.getProperty(TOPIC_HEARTBEAT_PREFIX.name());
        var topicPrefix = config.getProperty(TOPIC_PREFIX.name());
        var transactionTopic = String.format("%s.%s", topicPrefix, DEFAULT_TRANSACTION_TOPIC);
        var consumer =
                new DbzChangeEventConsumer(
                        connector,
                        sourceId,
                        heartbeatTopicPrefix,
                        transactionTopic,
                        topicPrefix,
                        new ArrayBlockingQueue<>(DEFAULT_QUEUE_CAPACITY));

        // Builds a debezium engine but not start it
        this.id = sourceId;
        this.changeEventConsumer = consumer;
        this.engine =
                DebeziumEngine.create(Connect.class)
                        .using(config)
                        .using(completionCallback)
                        .notifying(consumer)
                        .build();
    }

    /** Start to run the cdc engine */
    @Override
    public void run() {
        engine.run();
    }

    public long getId() {
        return id;
    }

    public void stop() throws Exception {
        engine.close();
    }

    public BlockingQueue<ConnectorServiceProto.GetEventStreamResponse> getOutputChannel() {
        return changeEventConsumer.getOutputChannel();
    }

    public DbzChangeEventConsumer getChangeEventConsumer() {
        return changeEventConsumer;
    }
}

```

## High-Level Overview

This file (`DbzCdcEngine.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 86
- Total characters: 3008
- Identifiers found: 24

### Extracted Identifiers

The following 24 identifiers were extracted from this file:

- `AbstractTopicNamingStrategy`
- `ArrayBlockingQueue`
- `BlockingQueue`
- `CommonConnectorConfig`
- `CompletionCallback`
- `ConnectorServiceProto`
- `DbzCdcEngine`
- `DbzChangeEventConsumer`
- `DebeziumEngine`
- `GetEventStreamResponse`
- `RisingWave`
- `build`
- `close`
- `create`
- `format`
- `getChangeEventConsumer`
- `getId`
- `getOutputChannel`
- `getProperty`
- `name`
- `notifying`
- `run`
- `stop`
- `using`

## Code Structure

### Functions/Methods (21 found)

- `0()`
- `DbzCdcEngine()`
- `getProperty()`
- `name()`
- `getProperty()`
- `name()`
- `format()`
- `DbzChangeEventConsumer()`
- `create()`
- `using()`
- `using()`
- `notifying()`
- `build()`
- `run()`
- `run()`
- `getId()`
- `stop()`
- `close()`
- `getOutputChannel()`
- `getOutputChannel()`
- `getChangeEventConsumer()`

### Types/Classes (1 found)

- `DbzCdcEngine`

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
