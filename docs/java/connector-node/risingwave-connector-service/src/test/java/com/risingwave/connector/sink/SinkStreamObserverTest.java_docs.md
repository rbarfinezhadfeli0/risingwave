# Documentation: SinkStreamObserverTest.java

## File Metadata
- **Path:** `java/connector-node/risingwave-connector-service/src/test/java/com/risingwave/connector/sink/SinkStreamObserverTest.java`
- **Type:** .java
- **Size:** 13157 characters, 273 lines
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

package com.risingwave.connector.sink;

import com.google.protobuf.ByteString;
import com.risingwave.connector.SinkWriterStreamObserver;
import com.risingwave.connector.TestUtils;
import com.risingwave.proto.ConnectorServiceProto;
import io.grpc.stub.StreamObserver;
import java.util.Map;
import org.junit.Assert;
import org.junit.Test;

public class SinkStreamObserverTest {

    public ConnectorServiceProto.SinkParam fileSinkParam =
            ConnectorServiceProto.SinkParam.newBuilder()
                    .setTableSchema(TestUtils.getMockTableProto())
                    .putAllProperties(
                            Map.of("output.path", "/tmp/rw-connector", "connector", "file"))
                    .build();

    @Test
    public void testOnNext_StartTaskValidation() {

        StreamObserver<ConnectorServiceProto.SinkWriterStreamResponse> testResponseObserver =
                createNoisyFailResponseObserver();
        SinkWriterStreamObserver sinkWriterStreamObserver =
                getMockSinkStreamObserver(testResponseObserver);
        ConnectorServiceProto.SinkWriterStreamRequest firstSync =
                ConnectorServiceProto.SinkWriterStreamRequest.newBuilder()
                        .setBarrier(
                                ConnectorServiceProto.SinkWriterStreamRequest.Barrier.newBuilder()
                                        .setEpoch(1)
                                        .setIsCheckpoint(true)
                                        .build())
                        .build();

        // test validation of start sink
        boolean exceptionThrown = false;
        try {
            sinkWriterStreamObserver.onNext(firstSync);
        } catch (RuntimeException e) {
            exceptionThrown = true;
            Assert.assertTrue(e.getMessage().toLowerCase().contains("sink is not initialized"));
        }
        if (!exceptionThrown) {
            Assert.fail(
                    "Expected exception not thrown: \"Sink is not initialized. Invoke `CreateSink` first.\"");
        }
    }

    private static StreamObserver<ConnectorServiceProto.SinkWriterStreamResponse>
            createNoisyFailResponseObserver() {
        return new StreamObserver<>() {
            @Override
            public void onNext(ConnectorServiceProto.SinkWriterStreamResponse sinkResponse) {
                // response ok
            }

            @Override
            public void onError(Throwable throwable) {
                throw new RuntimeException(throwable);
            }

            @Override
            public void onCompleted() {}
        };
    }

    private static SinkWriterStreamObserver getMockSinkStreamObserver(
            StreamObserver<ConnectorServiceProto.SinkWriterStreamResponse> testResponseObserver) {
        return new SinkWriterStreamObserver(testResponseObserver);
    }

    @Test
    public void testOnNext_syncValidation() {
        SinkWriterStreamObserver sinkWriterStreamObserver =
                getMockSinkStreamObserver(createNoisyFailResponseObserver());
        ConnectorServiceProto.SinkWriterStreamRequest startSink =
                ConnectorServiceProto.SinkWriterStreamRequest.newBuilder()
                        .setStart(
                                ConnectorServiceProto.SinkWriterStreamRequest.StartSink.newBuilder()
                                        .setSinkParam(fileSinkParam)
                                        .build())
                        .build();
        ConnectorServiceProto.SinkWriterStreamRequest firstSync =
                ConnectorServiceProto.SinkWriterStreamRequest.newBuilder()
                        .setBarrier(
                                ConnectorServiceProto.SinkWriterStreamRequest.Barrier.newBuilder()
                                        .setEpoch(0)
                                        .setIsCheckpoint(true)
                                        .build())
                        .build();
        ConnectorServiceProto.SinkWriterStreamRequest duplicateSync =
                ConnectorServiceProto.SinkWriterStreamRequest.newBuilder()
                        .setBarrier(
                                ConnectorServiceProto.SinkWriterStreamRequest.Barrier.newBuilder()
                                        .setEpoch(0)
                                        .setIsCheckpoint(true)
                                        .build())
                        .build();

        // test validation of sync
        boolean exceptionThrown = false;
        try {
            sinkWriterStreamObserver.onNext(startSink);
            sinkWriterStreamObserver.onNext(firstSync);
            sinkWriterStreamObserver.onNext(duplicateSync);
        } catch (RuntimeException e) {
            exceptionThrown = true;
            Assert.assertTrue(e.getMessage().toLowerCase().contains("epoch"));
        }
        if (!exceptionThrown) {
            Assert.fail("Expected exception not thrown: `No epoch assigned. Invoke `StartEpoch`.`");
        }
    }

    @Test
    public void testOnNext_startEpochValidation() {

        SinkWriterStreamObserver sinkWriterStreamObserver;
        ConnectorServiceProto.SinkWriterStreamRequest startSink =
                ConnectorServiceProto.SinkWriterStreamRequest.newBuilder()
                        .setStart(
                                ConnectorServiceProto.SinkWriterStreamRequest.StartSink.newBuilder()
                                        .setSinkParam(fileSinkParam)
                                        .build())
                        .build();
        ConnectorServiceProto.SinkWriterStreamRequest firstSync =
                ConnectorServiceProto.SinkWriterStreamRequest.newBuilder()
                        .setBarrier(
                                ConnectorServiceProto.SinkWriterStreamRequest.Barrier.newBuilder()
                                        .setEpoch(0)
                                        .setIsCheckpoint(true)
                                        .build())
                        .build();

        // test validation of start epoch
        sinkWriterStreamObserver = getMockSinkStreamObserver(createNoisyFailResponseObserver());
        sinkWriterStreamObserver.onNext(startSink);
        sinkWriterStreamObserver.onNext(firstSync);
    }

    // WARN! This test is skipped in CI pipeline see
    // `.github/workflows/connector-node-integration.yml`
    @Test
    public void testOnNext_writeValidation() {
        SinkWriterStreamObserver sinkWriterStreamObserver;

        ConnectorServiceProto.SinkWriterStreamRequest startSink =
                ConnectorServiceProto.SinkWriterStreamRequest.newBuilder()
                        .setStart(
                                ConnectorServiceProto.SinkWriterStreamRequest.StartSink.newBuilder()
                                        .setSinkParam(fileSinkParam))
                        .build();

        // Encoded StreamChunk: 1 'test'
        byte[] data1 =
                new byte[] {
                    8, 1, 18, 1, 1, 26, 20, 8, 2, 18, 6, 8, 1, 18, 2, 1, 1, 26, 8, 8, 1, 18, 4, 0,
                    0, 0, 1, 26, 42, 8, 6, 18, 6, 8, 1, 18, 2, 1, 1, 26, 20, 8, 1, 18, 16, 0, 0, 0,
                    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 26, 8, 8, 1, 18, 4, 116, 101, 115, 116
                };
        ConnectorServiceProto.SinkWriterStreamRequest firstWrite =
                ConnectorServiceProto.SinkWriterStreamRequest.newBuilder()
                        .setWriteBatch(
                                ConnectorServiceProto.SinkWriterStreamRequest.WriteBatch
                                        .newBuilder()
                                        .setEpoch(0)
                                        .setBatchId(1)
                                        .setStreamChunkPayload(
                                                ConnectorServiceProto.SinkWriterStreamRequest
                                                        .WriteBatch.StreamChunkPayload.newBuilder()
                                                        .setBinaryData(ByteString.copyFrom(data1))
                                                        .build()))
                        .build();

        ConnectorServiceProto.SinkWriterStreamRequest firstSync =
                ConnectorServiceProto.SinkWriterStreamRequest.newBuilder()
                        .setBarrier(
                                ConnectorServiceProto.SinkWriterStreamRequest.Barrier.newBuilder()
                                        .setEpoch(0)
                                        .setIsCheckpoint(true)
                                        .build())
                        .build();

        // Encoded StreamChunk: 2 'test'
        byte[] data2 =
                new byte[] {
                    8, 1, 18, 1, 1, 26, 20, 8, 2, 18, 6, 8, 1, 18, 2, 1, 1, 26, 8, 8, 1, 18, 4, 0,
                    0, 0, 2, 26, 42, 8, 6, 18, 6, 8, 1, 18, 2, 1, 1, 26, 20, 8, 1, 18, 16, 0, 0, 0,
                    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 26, 8, 8, 1, 18, 4, 116, 101, 115, 116
                };
        ConnectorServiceProto.SinkWriterStreamRequest secondWrite =
                ConnectorServiceProto.SinkWriterStreamRequest.newBuilder()
                        .setWriteBatch(
                                ConnectorServiceProto.SinkWriterStreamRequest.WriteBatch
                                        .newBuilder()
                                        .setEpoch(1)
                                        .setBatchId(2)
                                        .setStreamChunkPayload(
                                                ConnectorServiceProto.SinkWriterStreamRequest
                                                        .WriteBatch.StreamChunkPayload.newBuilder()
                                                        .setBinaryData(ByteString.copyFrom(data2))
                                                        .build()))
                        .build();

        ConnectorServiceProto.SinkWriterStreamRequest secondWriteWrongEpoch =
                ConnectorServiceProto.SinkWriterStreamRequest.newBuilder()
                        .setWriteBatch(
                                ConnectorServiceProto.SinkWriterStreamRequest.WriteBatch
                                        .newBuilder()
                                        .setEpoch(2)
                                        .setBatchId(3)
                                        .setStreamChunkPayload(
                                                ConnectorServiceProto.SinkWriterStreamRequest
                                                        .WriteBatch.StreamChunkPayload.newBuilder()
                                                        .setBinaryData(ByteString.copyFrom(data2))
                                                        .build()))
                        .build();

        boolean exceptionThrown = false;
        try {
            sinkWriterStreamObserver = getMockSinkStreamObserver(createNoisyFailResponseObserver());
            sinkWriterStreamObserver.onNext(startSink);
            sinkWriterStreamObserver.onNext(firstWrite);
            sinkWriterStreamObserver.onNext(firstWrite);
        } catch (RuntimeException e) {
            exceptionThrown = true;
            if (!e.getMessage().toLowerCase().contains("batch id")) {
                e.printStackTrace();
                Assert.fail("Expected `batch id`, but got " + e.getMessage());
            }
        }
        if (!exceptionThrown) {
            Assert.fail("Expected exception not thrown: `invalid batch id`");
        }

        exceptionThrown = false;
        try {
            sinkWriterStreamObserver = getMockSinkStreamObserver(createNoisyFailResponseObserver());
            sinkWriterStreamObserver.onNext(startSink);
            sinkWriterStreamObserver.onNext(firstWrite);
            sinkWriterStreamObserver.onNext(firstSync);
            sinkWriterStreamObserver.onNext(secondWrite); // with mismatched epoch
            sinkWriterStreamObserver.onNext(secondWriteWrongEpoch);
        } catch (RuntimeException e) {
            exceptionThrown = true;
            if (!e.getMessage().toLowerCase().contains("invalid epoch")) {
                e.printStackTrace();
                Assert.fail("Expected `invalid epoch`, but got " + e.getMessage());
            }
        }
        if (!exceptionThrown) {
            Assert.fail(
                    "Expected exception not thrown: `invalid epoch: expected write to epoch 2, got 1`");
        }
    }
}

```

## High-Level Overview

This file (`SinkStreamObserverTest.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 273
- Total characters: 13157
- Identifiers found: 48

### Extracted Identifiers

The following 48 identifiers were extracted from this file:

- `ByteString`
- `ConnectorServiceProto`
- `CreateSink`
- `RisingWave`
- `RuntimeException`
- `SinkParam`
- `SinkStreamObserverTest`
- `SinkWriterStreamObserver`
- `SinkWriterStreamRequest`
- `SinkWriterStreamResponse`
- `StartEpoch`
- `StartSink`
- `StreamChunk`
- `StreamChunkPayload`
- `StreamObserver`
- `TestUtils`
- `WriteBatch`
- `assertTrue`
- `build`
- `catch`
- `contains`
- `copyFrom`
- `createNoisyFailResponseObserver`
- `fail`
- `getMessage`
- `getMockSinkStreamObserver`
- `getMockTableProto`
- `newBuilder`
- `onCompleted`
- `onError`
- `onNext`
- `printStackTrace`
- `putAllProperties`
- `setBarrier`
- `setBatchId`
- `setBinaryData`
- `setEpoch`
- `setIsCheckpoint`
- `setSinkParam`
- `setStart`
- `setStreamChunkPayload`
- `setTableSchema`
- `setWriteBatch`
- `testOnNext_StartTaskValidation`
- `testOnNext_startEpochValidation`
- `testOnNext_syncValidation`
- `testOnNext_writeValidation`
- `toLowerCase`

## Code Structure

### Functions/Methods (161 found)

- `0()`
- `newBuilder()`
- `setTableSchema()`
- `getMockTableProto()`
- `putAllProperties()`
- `of()`
- `build()`
- `testOnNext_StartTaskValidation()`
- `createNoisyFailResponseObserver()`
- `getMockSinkStreamObserver()`
- `newBuilder()`
- `setBarrier()`
- `newBuilder()`
- `setEpoch()`
- `setIsCheckpoint()`
- `build()`
- `build()`
- `onNext()`
- `catch()`
- `assertTrue()`
- `getMessage()`
- `toLowerCase()`
- `contains()`
- `if()`
- `fail()`
- `createNoisyFailResponseObserver()`
- `onNext()`
- `onError()`
- `RuntimeException()`
- `onCompleted()`

_(... and 131 more)_

### Types/Classes (1 found)

- `SinkStreamObserverTest`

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
