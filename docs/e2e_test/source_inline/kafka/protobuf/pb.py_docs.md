# Documentation: pb.py

## File Metadata
- **Path:** `e2e_test/source_inline/kafka/protobuf/pb.py`
- **Type:** .py
- **Size:** 3094 characters, 106 lines
- **Language:** PY

## Original Source

```py
import sys
import json
import importlib
from google.protobuf.source_context_pb2 import SourceContext
from confluent_kafka import Producer
from confluent_kafka.serialization import (
    SerializationContext,
    MessageField,
)
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.protobuf import ProtobufSerializer


def delivery_report(err, msg):
    if err is not None:
        print("Delivery failed for User record {}: {}".format(msg.value(), err))


def get_user(i):
    return user_pb2.User(
        id=i,
        name="User_{}".format(i),
        address="Address_{}".format(i),
        city="City_{}".format(i),
        gender=user_pb2.MALE if i % 2 == 0 else user_pb2.FEMALE,
        sc=SourceContext(file_name="source/context_{:03}.proto".format(i)),
    )


def get_user_with_more_fields(i):
    return user_pb2.User(
        id=i,
        name="User_{}".format(i),
        address="Address_{}".format(i),
        city="City_{}".format(i),
        gender=user_pb2.MALE if i % 2 == 0 else user_pb2.FEMALE,
        sc=SourceContext(file_name="source/context_{:03}.proto".format(i)),
        age=100 + i,
    )


def send_to_kafka(
    producer_conf, schema_registry_conf, topic, num_records, get_user_fn, pb_message
):
    schema_registry_client = SchemaRegistryClient(schema_registry_conf)
    serializer = ProtobufSerializer(
        pb_message,
        schema_registry_client,
        {"use.deprecated.format": False, "skip.known.types": True},
    )

    producer = Producer(producer_conf)
    for i in range(num_records):
        user = get_user_fn(i)

        producer.produce(
            topic=topic,
            partition=0,
            key=json.dumps({"id": i}), # RisingWave does not handle key schema, so we use json
            value=serializer(user, SerializationContext(topic, MessageField.VALUE)),
            on_delivery=delivery_report,
        )
    producer.flush()
    print("Send {} records to kafka\n".format(num_records))


if __name__ == "__main__":
    if len(sys.argv) < 6:
        print(
            "pb.py <brokerlist> <schema-registry-url> <topic> <num-records> <pb_message>"
        )
        exit(1)

    broker_list = sys.argv[1]
    schema_registry_url = sys.argv[2]
    topic = sys.argv[3]
    num_records = int(sys.argv[4])
    pb_message = sys.argv[5]

    user_pb2 = importlib.import_module(f"{pb_message}_pb2")

    all_pb_messages = {
        "user": get_user,
        "user_with_more_fields": get_user_with_more_fields,
    }

    assert (
        pb_message in all_pb_messages
    ), f"pb_message must be one of {list(all_pb_messages.keys())}"

    schema_registry_conf = {"url": schema_registry_url}
    producer_conf = {"bootstrap.servers": broker_list}

    try:
        send_to_kafka(
            producer_conf,
            schema_registry_conf,
            topic,
            num_records,
            all_pb_messages[pb_message],
            user_pb2.User,
        )
    except Exception as e:
        print("Send Protobuf data to schema registry and kafka failed {}", e)
        exit(1)

```

## High-Level Overview

This file (`pb.py`) is part of the RisingWave repository.

### Python Source File

This is a Python source file. Python is a high-level, interpreted programming language.

## Detailed Analysis

### File Statistics
- Total lines: 106
- Total characters: 3094
- Identifiers found: 42

### Extracted Identifiers

The following 42 identifiers were extracted from this file:

- `MessageField`
- `Producer`
- `ProtobufSerializer`
- `RisingWave`
- `SchemaRegistryClient`
- `SerializationContext`
- `SourceContext`
- `User`
- `all_pb_messages`
- `assert`
- `broker_list`
- `confluent_kafka`
- `delivery_report`
- `dumps`
- `exit`
- `file_name`
- `flush`
- `format`
- `get_user`
- `get_user_fn`
- `get_user_with_more_fields`
- `import`
- `import_module`
- `int`
- `keys`
- `len`
- `list`
- `num_records`
- `on_delivery`
- `pb_message`
- `print`
- `produce`
- `producer_conf`
- `range`
- `schema_registry`
- `schema_registry_client`
- `schema_registry_conf`
- `schema_registry_url`
- `send_to_kafka`
- `serializer`
- `user_with_more_fields`
- `value`

## Code Structure

### Functions/Methods (4 found)

- `delivery_report()`
- `get_user()`
- `get_user_with_more_fields()`
- `send_to_kafka()`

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
