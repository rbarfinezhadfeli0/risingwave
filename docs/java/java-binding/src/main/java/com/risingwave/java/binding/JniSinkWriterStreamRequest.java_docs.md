# Documentation: JniSinkWriterStreamRequest.java

## File Metadata
- **Path:** `java/java-binding/src/main/java/com/risingwave/java/binding/JniSinkWriterStreamRequest.java`
- **Type:** .java
- **Size:** 2869 characters, 80 lines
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

package com.risingwave.java.binding;

import com.google.protobuf.InvalidProtocolBufferException;
import com.risingwave.proto.ConnectorServiceProto;

public class JniSinkWriterStreamRequest implements AutoCloseable {
    private final ConnectorServiceProto.SinkWriterStreamRequest pbRequest;
    private final StreamChunk chunk;
    private final long epoch;
    private final long batchId;
    private final boolean isPb;

    JniSinkWriterStreamRequest(ConnectorServiceProto.SinkWriterStreamRequest pbRequest) {
        this.pbRequest = pbRequest;
        this.chunk = null;
        this.epoch = 0;
        this.batchId = 0;
        this.isPb = true;
    }

    JniSinkWriterStreamRequest(StreamChunk chunk, long epoch, long batchId) {
        this.pbRequest = null;
        this.chunk = chunk;
        this.epoch = epoch;
        this.batchId = batchId;
        this.isPb = false;
    }

    public static JniSinkWriterStreamRequest fromSerializedPayload(byte[] payload) {
        try {
            return new JniSinkWriterStreamRequest(
                    ConnectorServiceProto.SinkWriterStreamRequest.parseFrom(payload));
        } catch (InvalidProtocolBufferException e) {
            throw new RuntimeException(e);
        }
    }

    public static JniSinkWriterStreamRequest fromStreamChunkOwnedPointer(
            long pointer, long epoch, long batchId) {
        return new JniSinkWriterStreamRequest(
                StreamChunk.fromOwnedPointer(pointer), epoch, batchId);
    }

    public ConnectorServiceProto.SinkWriterStreamRequest asPbRequest() {
        if (isPb) {
            return pbRequest;
        } else {
            return ConnectorServiceProto.SinkWriterStreamRequest.newBuilder()
                    .setWriteBatch(
                            ConnectorServiceProto.SinkWriterStreamRequest.WriteBatch.newBuilder()
                                    .setEpoch(epoch)
                                    .setBatchId(batchId)
                                    .setStreamChunkRefPointer(chunk.getPointer())
                                    .build())
                    .build();
        }
    }

    @Override
    public void close() throws Exception {
        if (!isPb && chunk != null) {
            this.chunk.close();
        }
    }
}

```

## High-Level Overview

This file (`JniSinkWriterStreamRequest.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 80
- Total characters: 2869
- Identifiers found: 23

### Extracted Identifiers

The following 23 identifiers were extracted from this file:

- `AutoCloseable`
- `ConnectorServiceProto`
- `InvalidProtocolBufferException`
- `JniSinkWriterStreamRequest`
- `RisingWave`
- `RuntimeException`
- `SinkWriterStreamRequest`
- `StreamChunk`
- `WriteBatch`
- `asPbRequest`
- `build`
- `catch`
- `close`
- `fromOwnedPointer`
- `fromSerializedPayload`
- `fromStreamChunkOwnedPointer`
- `getPointer`
- `newBuilder`
- `parseFrom`
- `setBatchId`
- `setEpoch`
- `setStreamChunkRefPointer`
- `setWriteBatch`

## Code Structure

### Functions/Methods (25 found)

- `0()`
- `JniSinkWriterStreamRequest()`
- `JniSinkWriterStreamRequest()`
- `fromSerializedPayload()`
- `JniSinkWriterStreamRequest()`
- `parseFrom()`
- `catch()`
- `RuntimeException()`
- `fromStreamChunkOwnedPointer()`
- `JniSinkWriterStreamRequest()`
- `fromOwnedPointer()`
- `asPbRequest()`
- `if()`
- `newBuilder()`
- `setWriteBatch()`
- `newBuilder()`
- `setEpoch()`
- `setBatchId()`
- `setStreamChunkRefPointer()`
- `getPointer()`
- `build()`
- `build()`
- `close()`
- `if()`
- `close()`

### Types/Classes (1 found)

- `JniSinkWriterStreamRequest`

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
