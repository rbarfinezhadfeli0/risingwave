# Documentation: MongoDbSourceTest.java

## File Metadata
- **Path:** `java/connector-node/risingwave-source-cdc-test/src/test/java/com/risingwave/connector/source/MongoDbSourceTest.java`
- **Type:** .java
- **Size:** 3396 characters, 93 lines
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

package com.risingwave.connector.source;

import com.risingwave.connector.ConnectorServiceImpl;
import com.risingwave.proto.ConnectorServiceProto;
import io.grpc.*;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.concurrent.Callable;
import java.util.concurrent.Executors;
import org.junit.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class MongoDbSourceTest {
    private static final Logger LOG = LoggerFactory.getLogger(MongoDbSourceTest.class.getName());

    public static Server connectorService =
            ServerBuilder.forPort(SourceTestClient.DEFAULT_PORT)
                    .addService(new ConnectorServiceImpl())
                    .build();

    public static SourceTestClient testClient =
            new SourceTestClient(
                    Grpc.newChannelBuilder(
                                    "localhost:" + SourceTestClient.DEFAULT_PORT,
                                    InsecureChannelCredentials.create())
                            .build());

    @BeforeClass
    public static void init() {
        try {
            connectorService.start();
        } catch (Exception e) {
            LOG.error("failed to start connector service", e);
            Assert.fail();
        }
    }

    @AfterClass
    public static void cleanup() {
        connectorService.shutdown();
    }

    // manually test
    @Test
    @Ignore
    public void testSnapshotLoad() throws Exception {
        Map<String, String> props = new HashMap<>();
        props.put("mongodb.url", "mongodb://localhost:27017/?replicaSet=rs0");
        props.put("collection.name", "dev.*");
        Iterator<ConnectorServiceProto.GetEventStreamResponse> eventStream =
                testClient.getEventStream(ConnectorServiceProto.SourceType.MONGODB, 3001, props);
        Callable<Integer> countTask =
                () -> {
                    int count = 0;
                    while (eventStream.hasNext()) {
                        List<ConnectorServiceProto.CdcMessage> messages =
                                eventStream.next().getEventsList();
                        for (ConnectorServiceProto.CdcMessage msg : messages) {
                            if (!msg.getPayload().isBlank()) {
                                count++;
                            }
                            // Only read 10 messages
                            if (count >= 10) {
                                return count;
                            }
                        }
                    }
                    return count;
                };

        var pool = Executors.newFixedThreadPool(1);
        var result = pool.submit(countTask);
        Assert.assertEquals(10, result.get().intValue());
    }
}

```

## High-Level Overview

This file (`MongoDbSourceTest.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 93
- Total characters: 3396
- Identifiers found: 43

### Extracted Identifiers

The following 43 identifiers were extracted from this file:

- `AfterClass`
- `BeforeClass`
- `CdcMessage`
- `ConnectorServiceImpl`
- `ConnectorServiceProto`
- `GetEventStreamResponse`
- `HashMap`
- `InsecureChannelCredentials`
- `LoggerFactory`
- `MongoDbSourceTest`
- `RisingWave`
- `ServerBuilder`
- `SourceTestClient`
- `SourceType`
- `addService`
- `assertEquals`
- `build`
- `catch`
- `cleanup`
- `create`
- `error`
- `fail`
- `for`
- `forPort`
- `get`
- `getEventStream`
- `getEventsList`
- `getLogger`
- `getName`
- `getPayload`
- `hasNext`
- `init`
- `intValue`
- `isBlank`
- `newChannelBuilder`
- `newFixedThreadPool`
- `next`
- `put`
- `shutdown`
- `start`
- `submit`
- `testSnapshotLoad`
- `while`

## Code Structure

### Functions/Methods (36 found)

- `0()`
- `getLogger()`
- `getName()`
- `forPort()`
- `addService()`
- `ConnectorServiceImpl()`
- `build()`
- `SourceTestClient()`
- `newChannelBuilder()`
- `create()`
- `build()`
- `init()`
- `start()`
- `catch()`
- `error()`
- `fail()`
- `cleanup()`
- `shutdown()`
- `testSnapshotLoad()`
- `put()`
- `put()`
- `getEventStream()`
- `while()`
- `hasNext()`
- `next()`
- `getEventsList()`
- `for()`
- `if()`
- `getPayload()`
- `isBlank()`

_(... and 6 more)_

### Types/Classes (1 found)

- `MongoDbSourceTest`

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
