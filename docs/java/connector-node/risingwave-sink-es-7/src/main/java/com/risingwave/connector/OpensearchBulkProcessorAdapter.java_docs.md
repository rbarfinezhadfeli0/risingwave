# Documentation: OpensearchBulkProcessorAdapter.java

## File Metadata
- **Path:** `java/connector-node/risingwave-sink-es-7/src/main/java/com/risingwave/connector/OpensearchBulkProcessorAdapter.java`
- **Type:** .java
- **Size:** 4326 characters, 105 lines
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

import com.risingwave.connector.EsSink.RequestTracker;
import java.util.concurrent.TimeUnit;
import org.opensearch.action.bulk.BackoffPolicy;
import org.opensearch.action.bulk.BulkProcessor;
import org.opensearch.action.delete.DeleteRequest;
import org.opensearch.action.update.UpdateRequest;
import org.opensearch.client.RequestOptions;
import org.opensearch.common.unit.TimeValue;
import org.opensearch.common.xcontent.XContentType;
import org.opensearch.core.common.unit.ByteSizeUnit;
import org.opensearch.core.common.unit.ByteSizeValue;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class OpensearchBulkProcessorAdapter implements BulkProcessorAdapter {
    private static final Logger LOG = LoggerFactory.getLogger(EsSink.class);
    private final RequestTracker requestTracker;
    BulkProcessor opensearchBulkProcessor;
    private int retryOnConflict;

    public OpensearchBulkProcessorAdapter(
            RequestTracker requestTracker,
            OpensearchRestHighLevelClientAdapter client,
            EsSinkConfig config) {
        BulkProcessor.Builder builder =
                BulkProcessor.builder(
                        (bulkRequest, bulkResponseActionListener) ->
                                client.bulkAsync(
                                        bulkRequest,
                                        RequestOptions.DEFAULT,
                                        bulkResponseActionListener),
                        new BulkListener(requestTracker));
        // flush the bulk every `batchNumMessages` rows
        builder.setBulkActions(config.getBatchNumMessages());
        // flush the bulk every `batchSizeKb` Kb
        builder.setBulkSize(new ByteSizeValue(config.getBatchSizeKb(), ByteSizeUnit.KB));
        // flush the bulk every 5 seconds whatever the number of requests
        builder.setFlushInterval(TimeValue.timeValueSeconds(5));
        // Set the number of concurrent requests
        builder.setConcurrentRequests(config.getConcurrentRequests());
        // Set a custom backoff policy which will initially wait for 100ms, increase exponentially
        // and retries up to three times.
        builder.setBackoffPolicy(
                BackoffPolicy.exponentialBackoff(TimeValue.timeValueMillis(100), 3));
        this.opensearchBulkProcessor = builder.build();
        this.requestTracker = requestTracker;
        this.retryOnConflict = config.getRetryOnConflict();
    }

    @Override
    public void flush() {
        opensearchBulkProcessor.flush();
    }

    @Override
    public void awaitClose(long timeout, TimeUnit unit) throws InterruptedException {
        opensearchBulkProcessor.awaitClose(timeout, unit);
    }

    @Override
    public void addRow(String index, String key, String doc, String routing)
            throws InterruptedException {
        UpdateRequest updateRequest;
        updateRequest =
                new UpdateRequest(index, key)
                        .doc(doc, XContentType.JSON)
                        .retryOnConflict(this.retryOnConflict);
        if (routing != null) {
            updateRequest.routing(routing);
        }
        updateRequest.docAsUpsert(true);
        this.requestTracker.addWriteTask();
        this.opensearchBulkProcessor.add(updateRequest);
    }

    @Override
    public void deleteRow(String index, String key, String routing) throws InterruptedException {
        DeleteRequest deleteRequest;
        deleteRequest = new DeleteRequest(index, key);
        if (routing != null) {
            deleteRequest.routing(routing);
        }
        this.requestTracker.addWriteTask();
        this.opensearchBulkProcessor.add(deleteRequest);
    }
}

```

## High-Level Overview

This file (`OpensearchBulkProcessorAdapter.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 105
- Total characters: 4326
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `BackoffPolicy`
- `BulkListener`
- `BulkProcessor`
- `BulkProcessorAdapter`
- `ByteSizeUnit`
- `ByteSizeValue`
- `DeleteRequest`
- `EsSink`
- `EsSinkConfig`
- `InterruptedException`
- `LoggerFactory`
- `OpensearchBulkProcessorAdapter`
- `OpensearchRestHighLevelClientAdapter`
- `RequestOptions`
- `RequestTracker`
- `RisingWave`
- `TimeUnit`
- `TimeValue`
- `UpdateRequest`
- `add`
- `addRow`
- `addWriteTask`
- `awaitClose`
- `build`
- `builder`
- `bulkAsync`
- `deleteRow`
- `doc`
- `docAsUpsert`
- `exponentialBackoff`
- `flush`
- `getBatchNumMessages`
- `getBatchSizeKb`
- `getConcurrentRequests`
- `getLogger`
- `getRetryOnConflict`
- `retryOnConflict`
- `routing`
- `setBackoffPolicy`
- `setBulkActions`
- `setBulkSize`
- `setConcurrentRequests`
- `setFlushInterval`
- `timeValueMillis`
- `timeValueSeconds`

## Code Structure

### Functions/Methods (39 found)

- `0()`
- `getLogger()`
- `OpensearchBulkProcessorAdapter()`
- `builder()`
- `bulkAsync()`
- `BulkListener()`
- `setBulkActions()`
- `getBatchNumMessages()`
- `setBulkSize()`
- `ByteSizeValue()`
- `getBatchSizeKb()`
- `setFlushInterval()`
- `timeValueSeconds()`
- `setConcurrentRequests()`
- `getConcurrentRequests()`
- `setBackoffPolicy()`
- `exponentialBackoff()`
- `timeValueMillis()`
- `build()`
- `getRetryOnConflict()`
- `flush()`
- `flush()`
- `awaitClose()`
- `awaitClose()`
- `addRow()`
- `UpdateRequest()`
- `doc()`
- `retryOnConflict()`
- `if()`
- `routing()`

_(... and 9 more)_

### Types/Classes (1 found)

- `OpensearchBulkProcessorAdapter`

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
