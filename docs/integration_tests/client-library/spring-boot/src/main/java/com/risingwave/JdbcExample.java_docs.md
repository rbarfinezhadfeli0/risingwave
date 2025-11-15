# Documentation: JdbcExample.java

## File Metadata
- **Path:** `integration_tests/client-library/spring-boot/src/main/java/com/risingwave/JdbcExample.java`
- **Type:** .java
- **Size:** 3300 characters, 99 lines
- **Language:** JAVA

## Original Source

```java
package com.risingwave;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.CommandLineRunner;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.annotation.Bean;
import org.springframework.jdbc.core.JdbcTemplate;

import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.Objects;

@SpringBootApplication
public class JdbcExample {
    @Autowired
    private JdbcTemplate jdbcTemplate;

    public static void main(String[] args) {
        SpringApplication.run(JdbcExample.class, args);
    }

    @Bean
    public CommandLineRunner commandLineRunner(SpringTestRepository repository) {
        return args -> {
            createTable();
            SpringTest alice = new SpringTest(1, "Alice");
            SpringTest bob = new SpringTest(2, true, (short) 10, 100, 1000, (float) 1.1, -9.99, "Bob", OffsetDateTime.of(2024, 1, 1, 10, 0, 59, 0, ZoneOffset.UTC));
            repository.save(alice);
            repository.save(bob);
            flush();

            SpringTest alice_tmp = repository.findById(alice.getId()).get();
            check(alice, alice_tmp);

            SpringTest bob_tmp = repository.findByName(bob.getName()).get(0);
            check(bob, bob_tmp);

            // update
            alice.setInteger(-1);
            alice.setDouble(9999.9999);
            repository.save(alice);
            flush();
            alice_tmp = repository.findById(alice.getId()).get();
            check(alice, alice_tmp);

            // delete
            repository.deleteById(alice.getId());
            assert repository.findById(alice.getId()).isEmpty();
            dropTable();
            System.out.println("done");
        };
    }

    private void check(SpringTest origin, SpringTest target) {
        assert origin.getId() == target.getId();
        assert Objects.equals(origin.getName(), target.getName());
        assert origin.getBoolean() == target.getBoolean();
        assert origin.getSmallint() == target.getSmallint();
        assert origin.getInteger() == target.getInteger();
        assert origin.getBigint() == target.getBigint();
        assert origin.getFloat() == target.getFloat();
        assert origin.getDouble() == target.getDouble();
        assert origin.getTimestampTZ().equals(target.getTimestampTZ());
    }

    private void flush() {
        String sql = "FLUSH;";
        jdbcTemplate.execute(sql);
    }

    private void dropTable() {
        String sql = "DROP TABLE IF EXISTS springtest;";
        System.out.println("running query: "+sql);
        jdbcTemplate.execute(sql);
        System.out.println("drop table done");
    }

    private void createTable() {
        String sql = """
        CREATE TABLE springtest (
          id INT,
          cboolean boolean,
          csmallint smallint,
          cinteger integer,
          cbigint bigint,
          cfloat real,
          cdouble double precision,
          name varchar,
          ctimestamptz timestamptz,
          PRIMARY KEY (id)
          );
        """;
        System.out.println("running query: "+sql);
        jdbcTemplate.execute(sql);
        System.out.println("create table done");
    }
}

```

## High-Level Overview

This file (`JdbcExample.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 99
- Total characters: 3300
- Identifiers found: 40

### Extracted Identifiers

The following 40 identifiers were extracted from this file:

- `CommandLineRunner`
- `JdbcExample`
- `JdbcTemplate`
- `KEY`
- `OffsetDateTime`
- `SpringApplication`
- `SpringBootApplication`
- `SpringTest`
- `SpringTestRepository`
- `ZoneOffset`
- `alice_tmp`
- `bob_tmp`
- `check`
- `commandLineRunner`
- `createTable`
- `deleteById`
- `dropTable`
- `equals`
- `execute`
- `findById`
- `findByName`
- `flush`
- `get`
- `getBigint`
- `getBoolean`
- `getDouble`
- `getFloat`
- `getId`
- `getInteger`
- `getName`
- `getSmallint`
- `getTimestampTZ`
- `isEmpty`
- `main`
- `println`
- `run`
- `save`
- `setDouble`
- `setInteger`
- `springtest`

## Code Structure

### Functions/Methods (66 found)

- `main()`
- `run()`
- `commandLineRunner()`
- `createTable()`
- `SpringTest()`
- `SpringTest()`
- `of()`
- `save()`
- `save()`
- `flush()`
- `findById()`
- `getId()`
- `get()`
- `check()`
- `findByName()`
- `getName()`
- `get()`
- `check()`
- `setInteger()`
- `setDouble()`
- `save()`
- `flush()`
- `findById()`
- `getId()`
- `get()`
- `check()`
- `deleteById()`
- `getId()`
- `findById()`
- `getId()`

_(... and 36 more)_

### Types/Classes (1 found)

- `JdbcExample`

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
