# Documentation: m20240618_072634_function_compressed_binary.rs

## File Metadata
- **Path:** `src/meta/model/migration/src/m20240618_072634_function_compressed_binary.rs`
- **Type:** .rs
- **Size:** 3038 characters, 76 lines
- **Language:** RS

## Original Source

```rs
use sea_orm_migration::prelude::*;

use crate::sea_orm::{DatabaseBackend, DbBackend, Statement};
use crate::utils::ColumnDefExt;

#[derive(DeriveMigrationName)]
pub struct Migration;

#[async_trait::async_trait]
impl MigrationTrait for Migration {
    async fn up(&self, manager: &SchemaManager) -> Result<(), DbErr> {
        // Fix mismatch column `compressed_binary` type and do data migration
        match manager.get_database_backend() {
            DbBackend::MySql => {
                // Creating function with compressed binary will fail in previous version, so we can
                // safely assume that the column is always empty and we can just modify the column type
                // without any data migration.
                manager
                    .alter_table(
                        Table::alter()
                            .table(Function::Table)
                            .modify_column(
                                ColumnDef::new(Function::CompressedBinary).rw_binary(manager),
                            )
                            .to_owned(),
                    )
                    .await?;
            }
            DbBackend::Postgres => {
                manager.get_connection().execute(Statement::from_string(
                    DatabaseBackend::Postgres,
                    "ALTER TABLE function ALTER COLUMN compressed_binary TYPE bytea USING compressed_binary::bytea",
                )).await?;
            }
            DbBackend::Sqlite => {
                // Sqlite does not support modifying column type, so we need to do data migration and column renaming.
                // Note that: all these DDLs are not transactional, so if some of them fail, we need to manually run it again.
                let conn = manager.get_connection();
                conn.execute(Statement::from_string(
                    DatabaseBackend::Sqlite,
                    "ALTER TABLE function ADD COLUMN compressed_binary_new BLOB",
                ))
                .await?;
                conn.execute(Statement::from_string(
                    DatabaseBackend::Sqlite,
                    "UPDATE function SET compressed_binary_new = compressed_binary",
                ))
                .await?;
                conn.execute(Statement::from_string(
                    DatabaseBackend::Sqlite,
                    "ALTER TABLE function DROP COLUMN compressed_binary",
                ))
                .await?;
                conn.execute(Statement::from_string(
                    DatabaseBackend::Sqlite,
                    "ALTER TABLE function RENAME COLUMN compressed_binary_new TO compressed_binary",
                ))
                .await?;
            }
        }

        Ok(())
    }

    async fn down(&self, _manager: &SchemaManager) -> Result<(), DbErr> {
        // DO nothing, the operations in `up` are idempotent and required to fix the column type mismatch.
        Ok(())
    }
}

#[derive(DeriveIden)]
enum Function {
    Table,
    CompressedBinary,
}

```

## High-Level Overview

This file (`m20240618_072634_function_compressed_binary.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 76
- Total characters: 3038
- Identifiers found: 39

### Extracted Identifiers

The following 39 identifiers were extracted from this file:

- `ADD`
- `ALTER`
- `ColumnDef`
- `ColumnDefExt`
- `CompressedBinary`
- `DROP`
- `DatabaseBackend`
- `DbBackend`
- `DbErr`
- `DeriveIden`
- `DeriveMigrationName`
- `Function`
- `Migration`
- `MigrationTrait`
- `MySql`
- `RENAME`
- `SET`
- `SchemaManager`
- `alter`
- `alter_table`
- `and`
- `async_trait`
- `compressed_binary`
- `compressed_binary_new`
- `derive`
- `down`
- `execute`
- `from_string`
- `get_connection`
- `get_database_backend`
- `mismatch`
- `modify_column`
- `new`
- `rw_binary`
- `sea_orm`
- `sea_orm_migration`
- `table`
- `to_owned`
- `with`

## Code Structure

### Functions/Methods (2 found)

- `up()`
- `down()`

### Types/Classes (2 found)

- `Migration`
- `Function`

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
