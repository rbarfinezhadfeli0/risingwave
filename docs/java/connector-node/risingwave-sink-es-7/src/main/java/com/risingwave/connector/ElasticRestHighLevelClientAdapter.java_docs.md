# Documentation: ElasticRestHighLevelClientAdapter.java

## File Metadata
- **Path:** `java/connector-node/risingwave-sink-es-7/src/main/java/com/risingwave/connector/ElasticRestHighLevelClientAdapter.java`
- **Type:** .java
- **Size:** 3501 characters, 90 lines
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

import java.io.IOException;
import org.apache.http.HttpHost;
import org.apache.http.auth.AuthScope;
import org.apache.http.auth.UsernamePasswordCredentials;
import org.apache.http.client.CredentialsProvider;
import org.apache.http.impl.client.BasicCredentialsProvider;
import org.elasticsearch.action.ActionListener;
import org.elasticsearch.action.bulk.BulkRequest;
import org.elasticsearch.action.bulk.BulkResponse;
import org.elasticsearch.action.search.SearchRequest;
import org.elasticsearch.action.search.SearchResponse;
import org.elasticsearch.client.Cancellable;
import org.elasticsearch.client.RequestOptions;
import org.elasticsearch.client.RestClient;
import org.elasticsearch.client.RestClientBuilder;
import org.elasticsearch.client.RestHighLevelClient;
import org.elasticsearch.client.RestHighLevelClientBuilder;

public class ElasticRestHighLevelClientAdapter implements AutoCloseable {
    RestHighLevelClient esClient;

    private static RestClientBuilder configureRestClientBuilder(
            RestClientBuilder builder, EsSinkConfig config) {
        // Possible config:
        // 1. Connection path prefix
        // 2. Username and password
        if (config.getPassword() != null && config.getUsername() != null) {
            final CredentialsProvider credentialsProvider = new BasicCredentialsProvider();
            credentialsProvider.setCredentials(
                    AuthScope.ANY,
                    new UsernamePasswordCredentials(config.getUsername(), config.getPassword()));
            builder.setHttpClientConfigCallback(
                    httpClientBuilder ->
                            httpClientBuilder.setDefaultCredentialsProvider(credentialsProvider));
        }
        // 3. Timeout
        return builder;
    }

    public ElasticRestHighLevelClientAdapter(HttpHost host, EsSinkConfig config) {
        this.esClient =
                new RestHighLevelClientBuilder(
                                configureRestClientBuilder(RestClient.builder(host), config)
                                        .build())
                        .setApiCompatibilityMode(true)
                        .build();
    }

    @Override
    public void close() throws IOException {
        esClient.close();
    }

    public boolean ping(RequestOptions options) throws IOException {
        boolean flag = esClient.ping(options);
        return flag;
    }

    public Cancellable bulkAsync(
            BulkRequest bulkRequest,
            RequestOptions options,
            ActionListener<BulkResponse> listener) {
        Cancellable cancellable = esClient.bulkAsync(bulkRequest, options, listener);
        return cancellable;
    }

    public SearchResponse search(SearchRequest searchRequest, RequestOptions options)
            throws IOException {
        return this.esClient.search(searchRequest, options);
    }
}

```

## High-Level Overview

This file (`ElasticRestHighLevelClientAdapter.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 90
- Total characters: 3501
- Identifiers found: 32

### Extracted Identifiers

The following 32 identifiers were extracted from this file:

- `ActionListener`
- `AuthScope`
- `AutoCloseable`
- `BasicCredentialsProvider`
- `BulkRequest`
- `BulkResponse`
- `CredentialsProvider`
- `ElasticRestHighLevelClientAdapter`
- `EsSinkConfig`
- `HttpHost`
- `RequestOptions`
- `RestClient`
- `RestClientBuilder`
- `RestHighLevelClient`
- `RestHighLevelClientBuilder`
- `RisingWave`
- `SearchRequest`
- `SearchResponse`
- `UsernamePasswordCredentials`
- `build`
- `builder`
- `bulkAsync`
- `close`
- `configureRestClientBuilder`
- `getPassword`
- `getUsername`
- `ping`
- `search`
- `setApiCompatibilityMode`
- `setCredentials`
- `setDefaultCredentialsProvider`
- `setHttpClientConfigCallback`

## Code Structure

### Functions/Methods (27 found)

- `0()`
- `configureRestClientBuilder()`
- `if()`
- `getPassword()`
- `getUsername()`
- `BasicCredentialsProvider()`
- `setCredentials()`
- `UsernamePasswordCredentials()`
- `getUsername()`
- `getPassword()`
- `setHttpClientConfigCallback()`
- `setDefaultCredentialsProvider()`
- `ElasticRestHighLevelClientAdapter()`
- `RestHighLevelClientBuilder()`
- `configureRestClientBuilder()`
- `builder()`
- `build()`
- `setApiCompatibilityMode()`
- `build()`
- `close()`
- `close()`
- `ping()`
- `ping()`
- `bulkAsync()`
- `bulkAsync()`
- `search()`
- `search()`

### Types/Classes (1 found)

- `ElasticRestHighLevelClientAdapter`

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
