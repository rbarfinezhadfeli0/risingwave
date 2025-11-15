# Documentation: test_database.py

## File Metadata
- **Path:** `integration_tests/client-library/python/test_database.py`
- **Type:** .py
- **Size:** 3918 characters, 153 lines
- **Language:** PY

## Original Source

```py
import pytest
from client import Client
from crud import SampleTableCrud
from materializeview import MaterializeView


@pytest.fixture
def db_connection():
    db = Client(
        host="risingwave-standalone",
        port="4566",
        database="dev",
        user="root",
        password=""
    )
    yield db
    db.disconnect()


@pytest.fixture
def crud_instance():
    return SampleTableCrud(
        host="risingwave-standalone",
        port="4566",
        database="dev",
        user="root",
        password=""
    )


@pytest.fixture
def mv_instance():
    return MaterializeView(
        host="risingwave-standalone",
        port="4566",
        database="dev",
        user="root",
        password=""
    )


def test_connect(db_connection):
    assert db_connection.connect() != None


def test_disconnect(db_connection):
    db_connection.connect()
    db_connection.disconnect()
    assert db_connection.connection is None


def test_table_creation(crud_instance, db_connection):
    cursor = db_connection.connect()
    cursor.execute("SET TRANSACTION READ WRITE;")
    crud_instance.create_table()

    cursor.execute("FLUSH;")
    cursor.execute(
        "SELECT table_name FROM information_schema.tables WHERE table_name = 'sample_table_py';")
    result = cursor.fetchone()[0]
    cursor.close()
    assert result == 'sample_table_py'


def test_data_insertion(crud_instance, db_connection):
    crud_instance.insert_data("John Doe", 25, 10000)

    cursor = db_connection.connect()
    cursor.execute("FLUSH;")
    cursor.execute("SELECT COUNT(*) FROM sample_table_py;")
    result = cursor.fetchone()
    result = result[0]
    cursor.close()

    assert result == 1


def test_data_updation(crud_instance, db_connection):
    crud_instance.update_data("John Doe", 12000)

    cursor = db_connection.connect()
    cursor.execute("FLUSH;")
    cursor.execute("SELECT salary FROM sample_table_py WHERE name='John Doe';")
    result = cursor.fetchone()
    result = result[0]
    cursor.close()
    assert result == 12000


def test_data_deletion(crud_instance, db_connection):
    crud_instance.delete_data("John Doe")

    cursor = db_connection.connect()
    cursor.execute("FLUSH;")
    cursor.execute(
        "SELECT EXISTS (SELECT 1 FROM sample_table_py WHERE name = 'John Doe');")
    result = cursor.fetchone()
    result = result[0]
    cursor.close()

    assert result == True


def test_table_drop(crud_instance, db_connection):
    crud_instance.table_drop()

    cursor = db_connection.connect()
    cursor.execute("FLUSH;")
    cursor.execute(
        "SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'sample_table_py');")
    result = cursor.fetchone()
    result = result[0]
    cursor.close()

    assert result is False


def test_mv_creation(mv_instance, db_connection):
    mv_instance.create_mv()
    cursor = db_connection.connect()
    cursor.execute("FLUSH;")
    cursor.execute(
        "SELECT EXISTS (SELECT 1 FROM pg_matviews WHERE matviewname = 'average_salary_view_py');")
    result = cursor.fetchone()[0]
    cursor.close()
    assert result is True


def test_mv_updation(db_connection, crud_instance):
    crud_instance.insert_data("Stark", 25, 13000)
    cursor = db_connection.connect()
    cursor.execute("FLUSH;")
    cursor.execute(
        "SELECT average_salary FROM average_salary_view_py WHERE age=25;")
    result = cursor.fetchone()[0]
    cursor.close()
    # assert result == 11250
    assert result == 12000


def test_mv_drop(crud_instance, mv_instance, db_connection):
    mv_instance.drop_mv()
    crud_instance.table_drop()
    cursor = db_connection.connect()
    cursor.execute("FLUSH;")
    cursor.execute(
        "SELECT EXISTS (SELECT 1 FROM pg_matviews WHERE matviewname = 'average_salary_view_py');")
    result = cursor.fetchone()
    result = result[0]
    cursor.close()

    assert result is False

```

## High-Level Overview

This file (`test_database.py`) is part of the RisingWave repository.

### Python Source File

This is a Python source file. Python is a high-level, interpreted programming language.

## Detailed Analysis

### File Statistics
- Total lines: 153
- Total characters: 3918
- Identifiers found: 36

### Extracted Identifiers

The following 36 identifiers were extracted from this file:

- `COUNT`
- `Client`
- `EXISTS`
- `MaterializeView`
- `SampleTableCrud`
- `average_salary`
- `average_salary_view_py`
- `close`
- `connect`
- `create_mv`
- `create_table`
- `crud_instance`
- `db_connection`
- `delete_data`
- `disconnect`
- `drop_mv`
- `execute`
- `fetchone`
- `information_schema`
- `insert_data`
- `mv_instance`
- `pg_matviews`
- `sample_table_py`
- `table_drop`
- `table_name`
- `test_connect`
- `test_data_deletion`
- `test_data_insertion`
- `test_data_updation`
- `test_disconnect`
- `test_mv_creation`
- `test_mv_drop`
- `test_mv_updation`
- `test_table_creation`
- `test_table_drop`
- `update_data`

## Code Structure

### Functions/Methods (13 found)

- `db_connection()`
- `crud_instance()`
- `mv_instance()`
- `test_connect()`
- `test_disconnect()`
- `test_table_creation()`
- `test_data_insertion()`
- `test_data_updation()`
- `test_data_deletion()`
- `test_table_drop()`
- `test_mv_creation()`
- `test_mv_updation()`
- `test_mv_drop()`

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
