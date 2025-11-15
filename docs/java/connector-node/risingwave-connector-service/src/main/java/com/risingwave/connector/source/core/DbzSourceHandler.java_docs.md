# Documentation: DbzSourceHandler.java

## File Metadata
- **Path:** `java/connector-node/risingwave-connector-service/src/main/java/com/risingwave/connector/source/core/DbzSourceHandler.java`
- **Type:** .java
- **Size:** 4636 characters, 117 lines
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

import com.risingwave.connector.api.source.SourceHandler;
import com.risingwave.connector.source.common.DbzConnectorConfig;
import com.risingwave.metrics.ConnectorNodeMetrics;
import com.risingwave.proto.ConnectorServiceProto.GetEventStreamResponse;
import io.grpc.Context;
import io.grpc.stub.ServerCallStreamObserver;
import java.util.concurrent.TimeUnit;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** handler for starting a debezium source connectors */
public class DbzSourceHandler implements SourceHandler {
    static final Logger LOG = LoggerFactory.getLogger(DbzSourceHandler.class);

    private final DbzConnectorConfig config;

    public DbzSourceHandler(DbzConnectorConfig config) {
        this.config = config;
    }

    class OnReadyHandler implements Runnable {
        private final DbzCdcEngineRunner runner;
        private final ServerCallStreamObserver<GetEventStreamResponse> responseObserver;

        public OnReadyHandler(
                DbzCdcEngineRunner runner,
                ServerCallStreamObserver<GetEventStreamResponse> responseObserver) {
            this.runner = runner;
            this.responseObserver = responseObserver;
        }

        @Override
        public void run() {
            while (runner.isRunning()) {
                try {
                    if (Context.current().isCancelled()) {
                        LOG.info(
                                "Engine#{}: Connection broken detected, stop the engine",
                                config.getSourceId());
                        runner.stop();
                        return;
                    }
                    // check whether the send queue has room for new messages
                    if (responseObserver.isReady()) {
                        // Thread will block on the channel to get output from engine
                        var resp =
                                runner.getEngine()
                                        .getOutputChannel()
                                        .poll(500, TimeUnit.MILLISECONDS);
                        if (resp != null) {
                            ConnectorNodeMetrics.incSourceRowsReceived(
                                    config.getSourceType().toString(),
                                    String.valueOf(config.getSourceId()),
                                    resp.getEventsCount());
                            LOG.debug(
                                    "Engine#{}: emit one chunk {} events to network ",
                                    config.getSourceId(),
                                    resp.getEventsCount());
                            responseObserver.onNext(resp);
                        }
                    } else { // back pressure detected, return to avoid oom
                        return;
                    }
                } catch (Exception e) {
                    LOG.error("Poll engine output channel fail. ", e);
                }
            }
        }
    }

    @Override
    public void startSource(ServerCallStreamObserver<GetEventStreamResponse> responseObserver) {
        var runner = DbzCdcEngineRunner.newCdcEngineRunner(config, responseObserver);
        if (runner == null) {
            responseObserver.onCompleted();
            return;
        }

        try {
            // Start the engine
            runner.start();
            LOG.info("Start consuming events of table {}", config.getSourceId());

            final OnReadyHandler onReadyHandler = new OnReadyHandler(runner, responseObserver);

            responseObserver.disableAutoRequest();
            responseObserver.setOnReadyHandler(onReadyHandler);

            onReadyHandler.run();

        } catch (Throwable t) {
            LOG.error("Cdc engine failed.", t);
            try {
                runner.stop();
            } catch (Exception e) {
                LOG.warn("Failed to stop Engine#{}", config.getSourceId(), e);
            }
        }
    }
}

```

## High-Level Overview

This file (`DbzSourceHandler.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 117
- Total characters: 4636
- Identifiers found: 41

### Extracted Identifiers

The following 41 identifiers were extracted from this file:

- `ConnectorNodeMetrics`
- `ConnectorServiceProto`
- `DbzCdcEngineRunner`
- `DbzConnectorConfig`
- `DbzSourceHandler`
- `GetEventStreamResponse`
- `LoggerFactory`
- `OnReadyHandler`
- `RisingWave`
- `ServerCallStreamObserver`
- `SourceHandler`
- `TimeUnit`
- `catch`
- `current`
- `debug`
- `disableAutoRequest`
- `error`
- `getEngine`
- `getEventsCount`
- `getLogger`
- `getOutputChannel`
- `getSourceId`
- `getSourceType`
- `incSourceRowsReceived`
- `info`
- `isCancelled`
- `isReady`
- `isRunning`
- `newCdcEngineRunner`
- `onCompleted`
- `onNext`
- `poll`
- `run`
- `setOnReadyHandler`
- `start`
- `startSource`
- `stop`
- `toString`
- `valueOf`
- `warn`
- `while`

## Code Structure

### Functions/Methods (48 found)

- `0()`
- `getLogger()`
- `DbzSourceHandler()`
- `OnReadyHandler()`
- `run()`
- `while()`
- `isRunning()`
- `if()`
- `current()`
- `isCancelled()`
- `info()`
- `getSourceId()`
- `stop()`
- `if()`
- `isReady()`
- `getEngine()`
- `getOutputChannel()`
- `poll()`
- `if()`
- `incSourceRowsReceived()`
- `getSourceType()`
- `toString()`
- `valueOf()`
- `getSourceId()`
- `getEventsCount()`
- `debug()`
- `getSourceId()`
- `getEventsCount()`
- `onNext()`
- `catch()`

_(... and 18 more)_

### Types/Classes (2 found)

- `DbzSourceHandler`
- `OnReadyHandler`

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
