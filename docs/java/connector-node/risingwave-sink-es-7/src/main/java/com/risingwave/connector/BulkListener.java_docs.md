# Documentation: BulkListener.java

## File Metadata
- **Path:** `java/connector-node/risingwave-sink-es-7/src/main/java/com/risingwave/connector/BulkListener.java`
- **Type:** .java
- **Size:** 3897 characters, 98 lines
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
import org.elasticsearch.action.bulk.BulkRequest;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class BulkListener
        implements org.elasticsearch.action.bulk.BulkProcessor.Listener,
                org.opensearch.action.bulk.BulkProcessor.Listener {
    private static final Logger LOG = LoggerFactory.getLogger(EsSink.class);
    private final RequestTracker requestTracker;

    public BulkListener(RequestTracker requestTracker) {
        this.requestTracker = requestTracker;
    }

    @Override
    public void beforeBulk(long executionId, org.elasticsearch.action.bulk.BulkRequest request) {
        LOG.debug("Sending bulk of {} actions to Elasticsearch.", request.numberOfActions());
    }

    @Override
    public void afterBulk(
            long executionId,
            org.elasticsearch.action.bulk.BulkRequest request,
            org.elasticsearch.action.bulk.BulkResponse response) {
        if (response.hasFailures()) {
            String errMessage =
                    String.format(
                            "Bulk of %d actions failed. Failure: %s",
                            request.numberOfActions(), response.buildFailureMessage());
            this.requestTracker.addErrResult(errMessage);
        } else {
            this.requestTracker.addOkResult(request.numberOfActions());
            LOG.debug("Sent bulk of {} actions to Elasticsearch.", request.numberOfActions());
        }
    }

    /** This method is called when the bulk failed and raised a Throwable */
    @Override
    public void afterBulk(long executionId, BulkRequest request, Throwable failure) {
        String errMessage =
                String.format(
                        "Bulk of %d actions failed. Failure: %s",
                        request.numberOfActions(), failure.getMessage());
        this.requestTracker.addErrResult(errMessage);
    }

    @Override
    public void beforeBulk(long executionId, org.opensearch.action.bulk.BulkRequest request) {
        LOG.debug("Sending bulk of {} actions to Opensearch.", request.numberOfActions());
    }

    @Override
    public void afterBulk(
            long executionId,
            org.opensearch.action.bulk.BulkRequest request,
            org.opensearch.action.bulk.BulkResponse response) {
        if (response.hasFailures()) {
            String errMessage =
                    String.format(
                            "Bulk of %d actions failed. Failure: %s",
                            request.numberOfActions(), response.buildFailureMessage());
            this.requestTracker.addErrResult(errMessage);
        } else {
            this.requestTracker.addOkResult(request.numberOfActions());
            LOG.debug("Sent bulk of {} actions to Opensearch.", request.numberOfActions());
        }
    }

    @Override
    public void afterBulk(
            long executionId, org.opensearch.action.bulk.BulkRequest request, Throwable failure) {
        String errMessage =
                String.format(
                        "Bulk of %d actions failed. Failure: %s",
                        request.numberOfActions(), failure.getMessage());
        this.requestTracker.addErrResult(errMessage);
    }
}

```

## High-Level Overview

This file (`BulkListener.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 98
- Total characters: 3897
- Identifiers found: 19

### Extracted Identifiers

The following 19 identifiers were extracted from this file:

- `BulkListener`
- `BulkProcessor`
- `BulkRequest`
- `BulkResponse`
- `EsSink`
- `LoggerFactory`
- `RequestTracker`
- `RisingWave`
- `addErrResult`
- `addOkResult`
- `afterBulk`
- `beforeBulk`
- `buildFailureMessage`
- `debug`
- `format`
- `getLogger`
- `getMessage`
- `hasFailures`
- `numberOfActions`

## Code Structure

### Functions/Methods (41 found)

- `0()`
- `getLogger()`
- `BulkListener()`
- `beforeBulk()`
- `debug()`
- `numberOfActions()`
- `afterBulk()`
- `if()`
- `hasFailures()`
- `format()`
- `numberOfActions()`
- `buildFailureMessage()`
- `addErrResult()`
- `addOkResult()`
- `numberOfActions()`
- `debug()`
- `numberOfActions()`
- `afterBulk()`
- `format()`
- `numberOfActions()`
- `getMessage()`
- `addErrResult()`
- `beforeBulk()`
- `debug()`
- `numberOfActions()`
- `afterBulk()`
- `if()`
- `hasFailures()`
- `format()`
- `numberOfActions()`

_(... and 11 more)_

### Types/Classes (1 found)

- `BulkListener`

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
