# Documentation: cli.py

## File Metadata
- **Path:** `integration_tests/scripts/compatibility/cli.py`
- **Type:** .py
- **Size:** 4506 characters, 113 lines
- **Language:** PY

## Original Source

```py
import click
from compatibility import *


@click.group()
def cli():
    pass


@click.command()
@click.option("--datatype-file", default="./compatibility/risingwave-datatypes.yml", help="data type file")
@click.option("--database-type", default="postgres", help="database type")
def gen_select_sql(datatype_file: str, database_type: str):
    database_type = database_type.lower()
    with open(datatype_file) as f:
        datatypes_map = yaml.safe_load(f)
        datatype_list = []
        for data_type in datatypes_map["datatypes"]:
            new_datatype = DataType(**data_type)
            if database_type == "mysql":
                new_datatype = MysqlDataType(**data_type)
            datatype_list.append(new_datatype)
            print(new_datatype.select_zero_sql())
            print(new_datatype.select_min_sql())
            print(new_datatype.select_max_sql())
            if data_type in ["postgres", "risingwave"]:
                print(new_datatype.select_array_zero_sql())
                print(new_datatype.select_array_min_sql())
                print(new_datatype.select_array_max_sql())


@click.command()
@click.option("--datatype-file", default="./mysql-cdc/mysql-datatypes.yml", help="data type file")
@click.option("--database-type", default="postgres", help="database type")
def gen_rw_ddl(datatype_file: str, database_type: str):
    with open(datatype_file) as f:
        with open(datatype_file) as f:
            datatypes_map = yaml.safe_load(f)
            datatype_list = []
            for data_type in datatypes_map["datatypes"]:
                new_datatype = DataType(**data_type)
                if database_type == "mysql":
                    new_datatype = MysqlDataType(**data_type)
                datatype_list.append(new_datatype)
            table_sql_generator = TableSqlGenerator(
                name='{}_all_types'.format(database_type),
                enable_array=False,
                enable_struct=False,
                pk_types=datatypes_map.get("pk_types", []),
                datatypes=datatype_list
            )
            print(table_sql_generator.create_table_sql(rw_table=True))


@click.command()
@click.option("--datatype-file", default="./compatibility/risingwave-datatypes.yml", help="data type file")
@click.option("--database-type", default="postgres", help="database type")
def gen_ddl_dml(datatype_file: str, database_type: str):
    database_type = database_type.lower()
    with open(datatype_file) as f:
        datatypes_map = yaml.safe_load(f)
        datatype_list = []
        for data_type in datatypes_map["datatypes"]:
            new_datatype = DataType(**data_type)
            if database_type == "mysql":
                new_datatype = MysqlDataType(**data_type)
            datatype_list.append(new_datatype)
        table_sql_generator = TableSqlGenerator(
            name='{}_all_types'.format(database_type),
            enable_array=False,
            enable_struct=False,
            pk_types=datatypes_map.get("pk_types", []),
            datatypes=datatype_list
        )
        if database_type == "mysql":
            table_sql_generator = TableSqlGenerator(
                name='{}_all_types'.format(database_type),
                enable_array=False,
                enable_struct=False,
                pk_types=datatypes_map.get("pk_types", []),
                datatypes=datatype_list
            )
        elif database_type == "postgres":
            table_sql_generator = PostgresTableSqlGenerator(
                name='{}_all_types'.format(database_type),
                enable_array=True,
                enable_struct=False,
                pk_types=datatypes_map.get("pk_types", []),
                datatypes=datatype_list
            )
        elif database_type == "risingwave":
            table_sql_generator = RisingwaveTableSqlGenerator(
                name='{}_all_types'.format(database_type),
                enable_array=True,
                enable_struct=True,
                pk_types=datatypes_map.get("pk_types", []),
                datatypes=datatype_list
            )

        print(table_sql_generator.drop_table_sql())
        print(table_sql_generator.create_table_sql())
        print(table_sql_generator.insert_zero_sql())
        print(table_sql_generator.insert_min_sql())
        print(table_sql_generator.insert_max_sql())


cli.add_command(gen_select_sql)
cli.add_command(gen_ddl_dml)
cli.add_command(gen_rw_ddl)

if __name__ == '__main__':
    cli()

```

## High-Level Overview

This file (`cli.py`) is part of the RisingWave repository.

### Python Source File

This is a Python source file. Python is a high-level, interpreted programming language.

## Detailed Analysis

### File Statistics
- Total lines: 113
- Total characters: 4506
- Identifiers found: 43

### Extracted Identifiers

The following 43 identifiers were extracted from this file:

- `DataType`
- `MysqlDataType`
- `PostgresTableSqlGenerator`
- `RisingwaveTableSqlGenerator`
- `TableSqlGenerator`
- `add_command`
- `append`
- `cli`
- `command`
- `create_table_sql`
- `data_type`
- `database_type`
- `datatype_file`
- `datatype_list`
- `datatypes_map`
- `drop_table_sql`
- `enable_array`
- `enable_struct`
- `file`
- `format`
- `gen_ddl_dml`
- `gen_rw_ddl`
- `gen_select_sql`
- `get`
- `group`
- `insert_max_sql`
- `insert_min_sql`
- `insert_zero_sql`
- `lower`
- `new_datatype`
- `open`
- `option`
- `pk_types`
- `print`
- `rw_table`
- `safe_load`
- `select_array_max_sql`
- `select_array_min_sql`
- `select_array_zero_sql`
- `select_max_sql`
- `select_min_sql`
- `select_zero_sql`
- `table_sql_generator`

## Code Structure

### Functions/Methods (4 found)

- `cli()`
- `gen_select_sql()`
- `gen_rw_ddl()`
- `gen_ddl_dml()`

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
