# Documentation: compatibility.py

## File Metadata
- **Path:** `integration_tests/scripts/compatibility/compatibility.py`
- **Type:** .py
- **Size:** 7328 characters, 226 lines
- **Language:** PY

## Original Source

```py
#!/usr/bin/python3

import yaml


class DataType:
    def __init__(self, name: str, length=None, zero=None, minimum=None, maximum=None, maximum_gen_py="", null="null",
                 aliases=None, rw_type=None):
        self.name = name
        self.length = length
        self.col_name = "c_" + self.name.replace(" ", "_")
        if self.length is not None:
            self.col_name = self.col_name + "_" + str(self.length)
        self.array_col_name = self.col_name + "_array"
        self.aliases = aliases
        self.zero = zero
        self.min = minimum
        self.max = maximum
        self.null = null
        self.rw_type = name
        if rw_type is not None:
            self.rw_type = rw_type
        if maximum_gen_py != "":
            exec("self.max={}".format(maximum_gen_py))

    def typ(self):
        if self.length is not None:
            return "{}({})".format(self.name, self.length)
        return self.name

    def cast(self, value):
        return '{}::{}'.format(value, self.typ())

    def array_cast(self, value):
        return '{}::{}'.format(value, self.array_type())

    def array_type(self):
        return self.typ() + "[]"

    def array_zero(self):
        return "array[]"

    def array_min(self):
        return "array[{}]".format(self.cast(self.min))

    def array_max(self):
        return "array[{}]".format(self.cast(self.max))

    def select_zero_sql(self):
        return "SELECT {};".format(self.cast(self.zero))

    def select_min_sql(self):
        return "SELECT {};".format(self.cast(self.min))

    def select_max_sql(self):
        return "SELECT {};".format(self.cast(self.max))

    def select_array_zero_sql(self):
        return "SELECT {};".format(self.array_cast(self.array_zero()))

    def select_array_min_sql(self):
        return "SELECT {}".format(self.array_cast(self.array_min()))

    def select_array_max_sql(self):
        return "SELECT {}".format(self.array_cast(self.array_max()))


class MysqlDataType(DataType):
    def cast(self, value):
        return "CAST({} AS {})".format(value, self.typ())


class TableSqlGenerator:
    def __init__(self, name: str, enable_array: bool, enable_struct: bool, pk_types: list[str],
                 datatypes: list[DataType]):
        self.table_name = name
        self.pk_types = pk_types
        self.datatypes = datatypes
        self.enable_array = enable_array
        self.enable_struct = enable_struct
        self.null = "null"

    def struct_type(self):
        pass

    def struct_values(self, value):
        return 'ROW({})'.format(value)

    def create_table_sql(self, rw_table=False):
        prefix = "CREATE TABLE IF NOT EXISTS " + self.table_name
        cols = "(\n"
        pk_col_names = []
        for data_type in self.datatypes:
            if cols != "(\n":
                cols += ",\n"
            col = data_type.col_name + " " + data_type.typ()
            if rw_table:
                col = data_type.col_name + " " + data_type.rw_type
            cols += col

            if data_type.name in self.pk_types:
                pk_col_names.append(data_type.col_name)
        if self.enable_array:
            for data_type in self.datatypes:
                cols += ",\n"
                cols += data_type.array_col_name + " " + data_type.array_type()
        if self.enable_struct:
            cols += ",\n"
            cols += "c_struct {}".format(self.struct_type())
        if self.pk_types:
            cols += ",\nPRIMARY KEY (" + ",".join(pk_col_names) + ")\n);"
        return prefix + cols

    def database_type(self):
        pass

    def drop_table_sql(self):
        return "DROP TABLE IF EXISTS {};".format(self.table_name)

    def insert_null_sql(self, ):
        prefix = "INSERT INTO " + self.table_name + "VALUES ("
        cols = ""
        for data_type in self.datatypes:
            if cols != "":
                cols += ","
            cols += data_type.null
        if self.enable_array:
            for data_type in self.datatypes:
                cols += ","
                cols += data_type.null
        if self.enable_struct:
            cols += "," + self.null
        return prefix + cols + ");"

    def zero_values(self):
        cols = ""
        for data_type in self.datatypes:
            if cols != "":
                cols += ","
            cols = '{} {}'.format(cols, data_type.zero)
        if self.enable_array:
            for data_type in self.datatypes:
                cols = '{}, {}'.format(cols, data_type.array_cast(data_type.array_zero()))
        if self.enable_struct:
            cols += "," + self.struct_values(cols)
        return cols

    def min_values(self):
        cols = ""
        for data_type in self.datatypes:
            if cols != "":
                cols += ","
            cols = '{} {}'.format(cols, data_type.min)
        if self.enable_array:
            for data_type in self.datatypes:
                cols = '{}, {}'.format(cols, data_type.array_cast(data_type.array_min()))
        if self.enable_struct:
            cols += "," + self.struct_values(cols)
        return cols

    def max_values(self):
        cols = ""
        for data_type in self.datatypes:
            if cols != "":
                cols += ","
            cols = '{} {}'.format(cols, data_type.max)
        if self.enable_array:
            for data_type in self.datatypes:
                cols = '{}, {}'.format(cols, data_type.array_cast(data_type.array_max()))
        if self.enable_struct:
            cols += "," + self.struct_values(cols)
        return cols

    def insert_zero_sql(self):
        prefix = "INSERT INTO " + self.table_name + " VALUES ("
        cols = self.zero_values()
        return prefix + cols + ");"

    def insert_min_sql(self):
        prefix = "INSERT INTO " + self.table_name + " VALUES ("
        cols = self.min_values()
        return prefix + cols + ");"

    def insert_max_sql(self):
        prefix = "INSERT INTO " + self.table_name + " VALUES ("
        cols = self.max_values()
        return prefix + cols + ");"


class RisingwaveTableSqlGenerator(TableSqlGenerator):
    def struct_type(self):
        cols = ""
        for data_type in self.datatypes:
            if cols != "":
                cols += ",\n"
            cols = cols + data_type.col_name + " " + data_type.typ()
        if self.enable_array:
            for data_type in self.datatypes:
                cols += ",\n"
                cols = cols + data_type.array_col_name + " " + data_type.array_type()
        return "struct <\n{}\n>".format(cols)


class PostgresTableSqlGenerator(TableSqlGenerator):
    def database_type(self):
        return "postgres"

    def struct_type(self):
        cols = ""
        for data_type in self.datatypes:
            if cols != "":
                cols += ",\n"
            cols = cols + data_type.col_name + " " + data_type.typ()
        if self.enable_array:
            for data_type in self.datatypes:
                cols += ",\n"
                cols = cols + data_type.array_col_name + " " + data_type.array_type()
        print("DROP TYPE IF EXISTS struct;")
        print("CREATE TYPE struct AS (\n{}\n);".format(cols))
        return "struct"


class MysqlTableSqlGenerator(TableSqlGenerator):
    def database_type(self):
        return "mysql"

```

## High-Level Overview

This file (`compatibility.py`) is part of the RisingWave repository.

### Python Source File

This is a Python source file. Python is a high-level, interpreted programming language.

## Detailed Analysis

### File Statistics
- Total lines: 226
- Total characters: 7328
- Identifiers found: 54

### Extracted Identifiers

The following 54 identifiers were extracted from this file:

- `CAST`
- `DataType`
- `KEY`
- `MysqlDataType`
- `MysqlTableSqlGenerator`
- `PostgresTableSqlGenerator`
- `ROW`
- `RisingwaveTableSqlGenerator`
- `TableSqlGenerator`
- `VALUES`
- `append`
- `array_cast`
- `array_col_name`
- `array_max`
- `array_min`
- `array_type`
- `array_zero`
- `c_struct`
- `cast`
- `col_name`
- `create_table_sql`
- `data_type`
- `database_type`
- `drop_table_sql`
- `enable_array`
- `enable_struct`
- `exec`
- `format`
- `insert_max_sql`
- `insert_min_sql`
- `insert_null_sql`
- `insert_zero_sql`
- `join`
- `max_values`
- `maximum_gen_py`
- `min_values`
- `pk_col_names`
- `pk_types`
- `print`
- `replace`
- `rw_table`
- `rw_type`
- `select_array_max_sql`
- `select_array_min_sql`
- `select_array_zero_sql`
- `select_max_sql`
- `select_min_sql`
- `select_zero_sql`
- `str`
- `struct_type`

_(... and 4 more)_

## Code Structure

### Functions/Methods (32 found)

- `__init__()`
- `typ()`
- `cast()`
- `array_cast()`
- `array_type()`
- `array_zero()`
- `array_min()`
- `array_max()`
- `select_zero_sql()`
- `select_min_sql()`
- `select_max_sql()`
- `select_array_zero_sql()`
- `select_array_min_sql()`
- `select_array_max_sql()`
- `cast()`
- `__init__()`
- `struct_type()`
- `struct_values()`
- `create_table_sql()`
- `database_type()`
- `drop_table_sql()`
- `insert_null_sql()`
- `zero_values()`
- `min_values()`
- `max_values()`
- `insert_zero_sql()`
- `insert_min_sql()`
- `insert_max_sql()`
- `struct_type()`
- `database_type()`

_(... and 2 more)_

### Types/Classes (6 found)

- `DataType`
- `MysqlDataType`
- `TableSqlGenerator`
- `RisingwaveTableSqlGenerator`
- `PostgresTableSqlGenerator`
- `MysqlTableSqlGenerator`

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
