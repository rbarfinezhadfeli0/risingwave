# Documentation: EsSinkTest.java

## File Metadata
- **Path:** `java/connector-node/risingwave-sink-es-7/src/test/java/com/risingwave/connector/sink/elasticsearch/EsSinkTest.java`
- **Type:** .java
- **Size:** 5046 characters, 121 lines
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

package com.risingwave.connector.sink.elasticsearch;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.fail;

import com.google.common.collect.Iterators;
import com.google.common.collect.Lists;
import com.risingwave.connector.ElasticRestHighLevelClientAdapter;
import com.risingwave.connector.EsSink;
import com.risingwave.connector.EsSinkConfig;
import com.risingwave.connector.api.TableSchema;
import com.risingwave.connector.api.sink.ArraySinkRow;
import com.risingwave.proto.Data;
import com.risingwave.proto.Data.DataType.TypeName;
import com.risingwave.proto.Data.Op;
import java.io.IOException;
import java.util.Map;
import org.apache.http.HttpHost;
import org.elasticsearch.action.search.SearchRequest;
import org.elasticsearch.action.search.SearchResponse;
import org.elasticsearch.client.RequestOptions;
import org.elasticsearch.index.query.QueryBuilders;
import org.elasticsearch.search.SearchHit;
import org.elasticsearch.search.SearchHits;
import org.elasticsearch.search.builder.SearchSourceBuilder;
import org.junit.Test;
import org.testcontainers.elasticsearch.ElasticsearchContainer;

public class EsSinkTest {

    static TableSchema getTestTableSchema() {
        return new TableSchema(
                Lists.newArrayList("id", "name"),
                Lists.newArrayList(
                        Data.DataType.newBuilder().setTypeName(TypeName.INT32).build(),
                        Data.DataType.newBuilder().setTypeName(TypeName.VARCHAR).build()),
                Lists.newArrayList("id", "name"));
    }

    public void testEsSink(ElasticsearchContainer container, String username, String password)
            throws IOException {
        EsSinkConfig config =
                new EsSinkConfig(container.getHttpHostAddress())
                        .withIndex("test")
                        .withDelimiter("$")
                        .withUsername(username)
                        .withPassword(password);
        config.setConnector("elasticsearch_v1");
        EsSink sink = new EsSink(config, getTestTableSchema());
        sink.write(
                Iterators.forArray(
                        new ArraySinkRow(
                                Op.INSERT, null, "1$Alice", "{\"id\":1,\"name\":\"Alice\"}"),
                        new ArraySinkRow(Op.INSERT, null, "2$Bob", "{\"id\":2,\"name\":\"Bob\"}")));
        sink.sync();
        // container is slow here, but our default flush time is 5s,
        // so 3s is enough for sync test
        try {
            Thread.sleep(3000);
        } catch (InterruptedException e) {
            fail(e.getMessage());
        }

        HttpHost host = HttpHost.create(config.getUrl());
        ElasticRestHighLevelClientAdapter client =
                new ElasticRestHighLevelClientAdapter(host, config);
        SearchRequest searchRequest = new SearchRequest("test");
        SearchSourceBuilder searchSourceBuilder = new SearchSourceBuilder();
        searchSourceBuilder.query(QueryBuilders.matchAllQuery());
        searchRequest.source(searchSourceBuilder);
        SearchResponse searchResponse = client.search(searchRequest, RequestOptions.DEFAULT);

        SearchHits hits = searchResponse.getHits();
        assertEquals(2, hits.getHits().length);

        SearchHit hit = hits.getAt(0);
        Map<String, Object> sourceAsMap = hit.getSourceAsMap();
        assertEquals(1, sourceAsMap.get("id"));
        assertEquals("Alice", sourceAsMap.get("name"));
        assertEquals("1$Alice", hit.getId());

        hit = hits.getAt(1);
        sourceAsMap = hit.getSourceAsMap();
        assertEquals(2, sourceAsMap.get("id"));
        assertEquals("Bob", sourceAsMap.get("name"));
        assertEquals("2$Bob", hit.getId());

        sink.drop();
    }

    @Test
    public void testElasticSearch() throws IOException {
        ElasticsearchContainer containerWithoutAuth =
                new ElasticsearchContainer("docker.elastic.co/elasticsearch/elasticsearch:7.11.0");
        containerWithoutAuth.start();
        testEsSink(containerWithoutAuth, null, null);
        containerWithoutAuth.stop();

        ElasticsearchContainer containerWithAuth =
                new ElasticsearchContainer("docker.elastic.co/elasticsearch/elasticsearch:7.11.0")
                        .withPassword("test");
        containerWithAuth.start();
        testEsSink(containerWithAuth, "elastic", "test");
        containerWithAuth.stop();
    }
}

```

## High-Level Overview

This file (`EsSinkTest.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 121
- Total characters: 5046
- Identifiers found: 54

### Extracted Identifiers

The following 54 identifiers were extracted from this file:

- `ArraySinkRow`
- `DataType`
- `ElasticRestHighLevelClientAdapter`
- `ElasticsearchContainer`
- `EsSink`
- `EsSinkConfig`
- `EsSinkTest`
- `HttpHost`
- `InterruptedException`
- `QueryBuilders`
- `RequestOptions`
- `RisingWave`
- `SearchHit`
- `SearchHits`
- `SearchRequest`
- `SearchResponse`
- `SearchSourceBuilder`
- `TableSchema`
- `TypeName`
- `assertEquals`
- `build`
- `catch`
- `create`
- `drop`
- `fail`
- `forArray`
- `get`
- `getAt`
- `getHits`
- `getHttpHostAddress`
- `getId`
- `getMessage`
- `getSourceAsMap`
- `getTestTableSchema`
- `getUrl`
- `matchAllQuery`
- `newArrayList`
- `newBuilder`
- `query`
- `search`
- `setConnector`
- `setTypeName`
- `sleep`
- `source`
- `start`
- `stop`
- `sync`
- `testElasticSearch`
- `testEsSink`
- `withDelimiter`

_(... and 4 more)_

## Code Structure

### Functions/Methods (70 found)

- `0()`
- `getTestTableSchema()`
- `TableSchema()`
- `newArrayList()`
- `newArrayList()`
- `newBuilder()`
- `setTypeName()`
- `build()`
- `newBuilder()`
- `setTypeName()`
- `build()`
- `newArrayList()`
- `testEsSink()`
- `EsSinkConfig()`
- `getHttpHostAddress()`
- `withIndex()`
- `withDelimiter()`
- `withUsername()`
- `withPassword()`
- `setConnector()`
- `EsSink()`
- `getTestTableSchema()`
- `write()`
- `forArray()`
- `ArraySinkRow()`
- `ArraySinkRow()`
- `sync()`
- `sleep()`
- `catch()`
- `fail()`

_(... and 40 more)_

### Types/Classes (1 found)

- `EsSinkTest`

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
