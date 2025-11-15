# Documentation: SinkCoordinatorStreamObserver.java

## File Metadata
- **Path:** `java/connector-node/risingwave-connector-service/src/main/java/com/risingwave/connector/SinkCoordinatorStreamObserver.java`
- **Type:** .java
- **Size:** 4926 characters, 114 lines
- **Language:** JAVA

## Original Source

```java
/*
 * Copyright 2025 RisingWave Labs
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

package com.risingwave.connector;

import com.risingwave.connector.api.TableSchema;
import com.risingwave.connector.api.sink.SinkCoordinator;
import com.risingwave.connector.api.sink.SinkFactory;
import com.risingwave.proto.ConnectorServiceProto;
import io.grpc.Status;
import io.grpc.stub.StreamObserver;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class SinkCoordinatorStreamObserver
        implements StreamObserver<ConnectorServiceProto.SinkCoordinatorStreamRequest> {
    private static final Logger LOG = LoggerFactory.getLogger(SinkCoordinatorStreamObserver.class);

    private final StreamObserver<ConnectorServiceProto.SinkCoordinatorStreamResponse>
            responseObserver;
    private SinkCoordinator coordinator = null;

    public SinkCoordinatorStreamObserver(
            StreamObserver<ConnectorServiceProto.SinkCoordinatorStreamResponse> responseObserver) {
        this.responseObserver = responseObserver;
    }

    @Override
    public void onNext(ConnectorServiceProto.SinkCoordinatorStreamRequest request) {
        try {
            if (request.hasStart()) {
                if (this.coordinator != null) {
                    throw Status.INVALID_ARGUMENT
                            .withDescription("sink coordinator has started")
                            .asRuntimeException();
                }
                ConnectorServiceProto.SinkParam param = request.getStart().getParam();
                SinkFactory factory = SinkUtils.getSinkFactory(SinkUtils.getConnectorName(param));
                TableSchema schema =
                        TableSchema.fromProto(request.getStart().getParam().getTableSchema());
                this.coordinator =
                        factory.createCoordinator(
                                schema, request.getStart().getParam().getPropertiesMap());
                this.responseObserver.onNext(
                        ConnectorServiceProto.SinkCoordinatorStreamResponse.newBuilder()
                                .setStart(
                                        ConnectorServiceProto.SinkCoordinatorStreamResponse
                                                .StartResponse.newBuilder()
                                                .build())
                                .build());
            } else if (request.hasCommit()) {
                if (this.coordinator == null) {
                    throw Status.INVALID_ARGUMENT
                            .withDescription("commit without initialize the coordinator")
                            .asRuntimeException();
                }
                this.coordinator.commit(
                        request.getCommit().getEpoch(), request.getCommit().getMetadataList());
                this.responseObserver.onNext(
                        ConnectorServiceProto.SinkCoordinatorStreamResponse.newBuilder()
                                .setCommit(
                                        ConnectorServiceProto.SinkCoordinatorStreamResponse
                                                .CommitResponse.newBuilder()
                                                .setEpoch(request.getCommit().getEpoch())
                                                .build())
                                .build());

            } else {
                throw Status.INVALID_ARGUMENT
                        .withDescription(String.format("invalid argument: %s", request))
                        .asRuntimeException();
            }
        } catch (Exception ex) {
            String errString =
                    String.format("get error when processing coordinator stream: %s", ex);
            LOG.error(errString);
            this.responseObserver.onError(Status.INTERNAL.withDescription(errString).asException());
        }
    }

    @Override
    public void onError(Throwable throwable) {
        LOG.error("coordinator stream receive error {}", throwable.toString());
        cleanUp();
        this.responseObserver.onError(
                Status.INTERNAL.withDescription("stopped with error").asException());
    }

    @Override
    public void onCompleted() {
        cleanUp();
        this.responseObserver.onCompleted();
    }

    void cleanUp() {
        if (this.coordinator != null) {
            this.coordinator.drop();
        }
    }
}

```

## High-Level Overview

This file (`SinkCoordinatorStreamObserver.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 114
- Total characters: 4926
- Identifiers found: 46

### Extracted Identifiers

The following 46 identifiers were extracted from this file:

- `CommitResponse`
- `ConnectorServiceProto`
- `LoggerFactory`
- `RisingWave`
- `SinkCoordinator`
- `SinkCoordinatorStreamObserver`
- `SinkCoordinatorStreamRequest`
- `SinkCoordinatorStreamResponse`
- `SinkFactory`
- `SinkParam`
- `SinkUtils`
- `StartResponse`
- `StreamObserver`
- `TableSchema`
- `asException`
- `asRuntimeException`
- `build`
- `catch`
- `cleanUp`
- `commit`
- `createCoordinator`
- `drop`
- `error`
- `format`
- `fromProto`
- `getCommit`
- `getConnectorName`
- `getEpoch`
- `getLogger`
- `getMetadataList`
- `getParam`
- `getPropertiesMap`
- `getSinkFactory`
- `getStart`
- `getTableSchema`
- `hasCommit`
- `hasStart`
- `newBuilder`
- `onCompleted`
- `onError`
- `onNext`
- `setCommit`
- `setEpoch`
- `setStart`
- `toString`
- `withDescription`

## Code Structure

### Functions/Methods (68 found)

- `0()`
- `getLogger()`
- `SinkCoordinatorStreamObserver()`
- `onNext()`
- `if()`
- `hasStart()`
- `if()`
- `withDescription()`
- `asRuntimeException()`
- `getStart()`
- `getParam()`
- `getSinkFactory()`
- `getConnectorName()`
- `fromProto()`
- `getStart()`
- `getParam()`
- `getTableSchema()`
- `createCoordinator()`
- `getStart()`
- `getParam()`
- `getPropertiesMap()`
- `onNext()`
- `newBuilder()`
- `setStart()`
- `newBuilder()`
- `build()`
- `build()`
- `if()`
- `hasCommit()`
- `if()`

_(... and 38 more)_

### Types/Classes (1 found)

- `SinkCoordinatorStreamObserver`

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
