# Documentation: union.slt

## File Metadata
- **Path:** `e2e_test/source_inline/kafka/avro/union.slt`
- **Type:** .slt
- **Size:** 4322 characters, 176 lines
- **Language:** SLT

## Original Source

```slt
control substitution on

system ok
rpk topic delete 'avro-union' || true; \
(rpk sr subject delete 'avro-union-value' && rpk sr subject delete 'avro-union-value' --permanent) || true;
rpk topic create avro-union

system ok
sr_register avro-union-value AVRO <<EOF
{
  "type": "record",
  "name": "Root",
  "fields": [
    {
      "name": "unionType",
      "type": ["int", "string"]
    },
    {
      "name": "unionTypeComplex",
      "type": [
        "null",
        {"type": "record", "name": "Email","fields": [{"name":"inner","type":"string"}]},
        {"type": "record", "name": "Fax","fields": [{"name":"inner","type":"int"}]},
        {"type": "record", "name": "Sms","fields": [{"name":"inner","type":"int"}]}
      ]
    },
    {
        "name": "enumField",
        "type": ["null", "int", {
            "type": "enum",
            "name": "myEnum",
            "namespace": "my.namespace",
            "symbols": ["A", "B", "C", "D"]
        }],
        "default": null
    }
  ]
}
EOF

system ok
cat<<EOF | rpk topic produce avro-union --schema-id=topic
{"unionType": {"int":1}, "unionTypeComplex": {"Sms": {"inner":6}},  "enumField": {"my.namespace.myEnum": "A"}}
{"unionType": {"string":"2"}, "unionTypeComplex": {"Fax": {"inner":6}}}
{"unionType": {"int":3}, "unionTypeComplex": {"Email": {"inner":"a@b.c"}}, "enumField": {"int":66}}
EOF

statement error
create source avro_union
WITH (
    ${RISEDEV_KAFKA_WITH_OPTIONS_COMMON},
    topic = 'avro-union'
)
FORMAT PLAIN ENCODE AVRO (
    schema.registry = '${RISEDEV_SCHEMA_REGISTRY_URL}'
);
----
db error: ERROR: Failed to run the query

Caused by these errors (recent errors listed first):
  1: connector error
  2: failed to convert Avro union to struct
  3: Feature is not yet implemented: Avro named type used in Union type: Record(RecordSchema { name: Name { name: "Email", namespace: None }, aliases: None, doc: None, fields: [RecordField { name: "inner", doc: None, aliases: None, default: None, schema: String, order: Ascending, position: 0, custom_attributes: {} }], lookup: {"inner": 0}, attributes: {} })
Tracking issue: https://github.com/risingwavelabs/risingwave/issues/17632


# FIXME: The following is the current buggy result.


# query ? rowsort
# select * from avro_union
# ----
# ("(a@b.c)",,)
# (,"(6)",)
# (,"(6)",)

# # Demonstrate how to access union variants (struct fields) below:
# # Note that we need to use quotes.

# query ? rowsort
# select ("enumField")."my.namespace.myEnum" from avro_union;
# ----
# A
# NULL
# NULL

# # To output the union’s tag (i.e. case in protobuf), a case-when can be used.
# query ? rowsort
# select
# case
#   when ("unionTypeComplex")."Sms" is not null then 'Sms'
#   when ("unionTypeComplex")."Fax" is not null then 'Fax'
#   when ("unionTypeComplex")."Email"  is not null then 'Email'
#   else null -- optional
# end
# from avro_union;
# ----
# Email
# Fax
# Fax



system ok
rpk topic delete 'avro-union-simple' || true; \
(rpk sr subject delete 'avro-union-simple-value' && rpk sr subject delete 'avro-union-simple-value' --permanent) || true;
rpk topic create avro-union-simple

system ok
sr_register avro-union-simple-value AVRO <<EOF
{
  "type": "record",
  "name": "Root",
  "fields": [
    {
      "name": "unionType",
      "type": ["int", "string", "null", "boolean"]
    }
  ]
}
EOF

system ok
cat<<EOF | rpk topic produce avro-union-simple --schema-id=topic
{"unionType": {"int":1}}
{"unionType": {"string":"2"}}
{"unionType": {"boolean": true}}
{"unionType": null}
EOF

statement ok
create source avro_union
WITH (
    ${RISEDEV_KAFKA_WITH_OPTIONS_COMMON},
    topic = 'avro-union-simple'
)
FORMAT PLAIN ENCODE AVRO (
    schema.registry = '${RISEDEV_SCHEMA_REGISTRY_URL}'
);


query ? rowsort
select * from avro_union
----
(,,t)
(,2,)
(1,,)
NULL

# Demonstrate how to access union variants (struct fields) below:
# Note that we need to use quotes.

query ? rowsort
select ("unionType")."string" from avro_union;
----
2
NULL
NULL
NULL

# To output the union’s tag (i.e. case in protobuf), a case-when can be used.
query ? rowsort
select
case
  when ("unionType")."int" is not null then 'int'
  when ("unionType")."string" is not null then 'string'
  when ("unionType")."boolean"  is not null then 'boolean'
  else null -- optional
end
from avro_union;
----
NULL
boolean
int
string

```

## High-Level Overview

This file (`union.slt`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 176
- Total characters: 4322
- Identifiers found: 15

### Extracted Identifiers

The following 15 identifiers were extracted from this file:

- `AVRO`
- `Record`
- `RecordField`
- `RecordSchema`
- `WITH`
- `avro_union`
- `custom_attributes`
- `errors`
- `fields`
- `select`
- `sr_register`
- `tag`
- `used`
- `variants`
- `when`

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
