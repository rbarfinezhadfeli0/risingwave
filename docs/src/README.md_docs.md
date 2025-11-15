# Documentation: README.md

## File Metadata
- **Path:** `src/README.md`
- **Type:** .md
- **Size:** 3657 characters, 77 lines
- **Language:** MD

## Original Source

```md
## Introduction

Almost all components of RisingWave are developed in rust, and they are split to several crates:

1. `config` contains default configurations for servers.
2. `prost` contains generated protobuf rust code, e.g. grpc definition and message definition.
3. `stream` contains our stream compute engine, read [Stream Engine][stream-engine] for more details.
4. `batch` contains our batch compute engine for queries against materialized views.
5. `frontend` contains our SQL query planner and scheduler.
6. `storage` contains our cloud native storage engine, read [State Store Overview][state-store] for more details.
7. `meta` contains our meta engine, read [Meta Service][meta-service] for more details.
8. `utils` contains several independent util crates which helps to simplify development. We plan to publish them to [crates.io](https://crates.io/) in future when they are more mature.
9. `cmd` contains all binaries, and `cmd_all` contains the all-in-one binary `risingwave`.
10. `risedevtool` is an awesome developer tool for RisingWave, read [RiseDev Guide][risedev] for more details.

[stream-engine]: https://github.com/risingwavelabs/risingwave/blob/main/docs/streaming-overview.md
[state-store]: https://github.com/risingwavelabs/risingwave/blob/main/docs/state-store-overview.md
[meta-service]: https://github.com/risingwavelabs/risingwave/blob/main/docs/meta-service.md
[risedev]: https://github.com/risingwavelabs/risingwave/tree/main/src/risedevtool

## Understanding RisingWave Macros

RisingWave uses a lot of macros to simplify development.
You may choose the read to macro definition directly,
but something complementary / easier is to use `cargo expand`
to expand the macro and read the expanded code.

You can also setup `rust-analyzer` in the editor to expand macros on the fly.
See https://rust-analyzer.github.io/manual.html#expand-macro-recursively.
This is the **better option** if you want to understand the code interactively.

### Example 1: declarative macro `commit_meta!()`

For instance, within `meta::manager::catalog::CatalogManager::finish_create_table_procedure`
there's a call to the macro `commit_meta!()`.

To understand it, first I dump the expanded code to a file:

```bash
cargo expand -p risingwave_meta > meta.rs
```

Then I search for the function call `finish_create_table_procedure` in my editor,
and compare the original code with the expanded code in `meta.rs`.

From there I can see that it does the following, followed by some instrumentation code which can be ignored:
```text
async {
    tables.apply_to_txn(&mut trx)?;
    self.env.meta_store().txn(trx).await?;
    tables.commit();
    MetaResult::Ok(())
}.instrument(/* ... */)
```

### Example 2: Procedural macro `aggregate`

The other example would be the `#[aggregate]` procedural macro.

To understand it, first I dump the expanded code to a file:

```bash
cargo expand -p risingwave_expr > expr.rs
```

Then we identify the `#[aggregate]` macro call to examine. In this case it's `string_agg`.

First, we know that `cargo expand` merges the individual modules into one big file, namespaced by the module name.

In this case `string_agg` is its own module, so we can search for `mod string_agg` in the `expr.rs` we just generated.

We can see that the expanded `string_agg` now also contains `extern fn string_agg_varchar_varchar_varchar`.

Reading the code we understand now that it does the following:
1. Register it to a global registry for aggregates.
2. "it" here refers to an `AggFuncSig`, whose definition we can checkout.
3. Of note is that it will generate an anonymous struct which implements the `AggregateFunction` trait.
```

## High-Level Overview

This file (`README.md`) is part of the RisingWave repository.

### Markdown Documentation

This is a Markdown documentation file.

## Detailed Analysis

### File Statistics
- Total lines: 77
- Total characters: 3657
- Identifiers found: 20

### Extracted Identifiers

The following 20 identifiers were extracted from this file:

- `AggFuncSig`
- `AggregateFunction`
- `CatalogManager`
- `MetaResult`
- `RiseDev`
- `RisingWave`
- `apply_to_txn`
- `call`
- `cmd_all`
- `commit`
- `commit_meta`
- `finish_create_table_procedure`
- `instrument`
- `meta_store`
- `risingwave_expr`
- `risingwave_meta`
- `string_agg`
- `string_agg_varchar_varchar_varchar`
- `txn`
- `which`

## Code Structure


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
