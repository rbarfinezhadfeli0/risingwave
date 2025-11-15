# Documentation: UdfExample.java

## File Metadata
- **Path:** `e2e_test/udf/remote_java/src/main/java/com/example/UdfExample.java`
- **Type:** .java
- **Size:** 11109 characters, 344 lines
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

package com.example;

import com.google.gson.Gson;
import com.risingwave.functions.DataTypeHint;
import com.risingwave.functions.PeriodDuration;
import com.risingwave.functions.ScalarFunction;
import com.risingwave.functions.TableFunction;
import com.risingwave.functions.UdfServer;
import java.io.IOException;
import java.math.BigDecimal;
import java.math.BigInteger;
import java.nio.ByteBuffer;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.util.Iterator;
import java.util.stream.IntStream;
import java.util.stream.Stream;

public class UdfExample {
    public static void main(String[] args) throws IOException {
        try (var server = new UdfServer("localhost", 8815)) {
            server.addFunction("int_42", new Int42());
            server.addFunction("float_to_decimal", new FloatToDecimal());
            server.addFunction("sleep", new Sleep());
            server.addFunction("gcd", new Gcd());
            server.addFunction("gcd3", new Gcd3());
            server.addFunction("extract_tcp_info", new ExtractTcpInfo());
            server.addFunction("hex_to_dec", new HexToDec());
            server.addFunction("decimal_add", new DecimalAdd());
            server.addFunction("array_access", new ArrayAccess());
            server.addFunction("jsonb_access", new JsonbAccess());
            server.addFunction("jsonb_concat", new JsonbConcat());
            server.addFunction("jsonb_array_identity", new JsonbArrayIdentity());
            server.addFunction("jsonb_array_struct_identity", new JsonbArrayStructIdentity());
            server.addFunction("return_all", new ReturnAll());
            server.addFunction("return_all_arrays", new ReturnAllArrays());
            server.addFunction("series", new Series());
            server.addFunction("split", new Split());

            server.start();
            server.awaitTermination();
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public static class Int42 implements ScalarFunction {
        public int eval() {
            return 42;
        }
    }

    public static class FloatToDecimal implements ScalarFunction {
        public BigDecimal eval(Double f) {
            return new BigDecimal(f);
        }
    }

    public static class Sleep implements ScalarFunction {
        public int eval(int x) {
            try {
                Thread.sleep(x * 1000);
            } catch (InterruptedException e) {
                e.printStackTrace();
            }
            return 0;
        }
    }

    public static class Gcd implements ScalarFunction {
        public int eval(int a, int b) {
            while (b != 0) {
                int temp = b;
                b = a % b;
                a = temp;
            }
            return a;
        }
    }

    public static class Gcd3 implements ScalarFunction {
        public int eval(int a, int b, int c) {
            var gcd = new Gcd();
            return gcd.eval(gcd.eval(a, b), c);
        }
    }

    public static class ExtractTcpInfo implements ScalarFunction {
        public static class TcpPacketInfo {
            public String srcAddr;
            public String dstAddr;
            public short srcPort;
            public short dstPort;
        }

        public TcpPacketInfo eval(byte[] tcpPacket) {
            var info = new TcpPacketInfo();
            var buffer = ByteBuffer.wrap(tcpPacket);
            info.srcAddr = intToIpAddr(buffer.getInt(12));
            info.dstAddr = intToIpAddr(buffer.getInt(16));
            info.srcPort = buffer.getShort(20);
            info.dstPort = buffer.getShort(22);
            return info;
        }

        static String intToIpAddr(int addr) {
            return String.format(
                    "%d.%d.%d.%d",
                    (addr >> 24) & 0xff, (addr >> 16) & 0xff, (addr >> 8) & 0xff, addr & 0xff);
        }
    }

    public static class HexToDec implements ScalarFunction {
        public BigDecimal eval(String hex) {
            if (hex == null) {
                return null;
            }
            return new BigDecimal(new BigInteger(hex, 16));
        }
    }

    public static class DecimalAdd implements ScalarFunction {
        public BigDecimal eval(BigDecimal a, BigDecimal b) {
            return a.add(b);
        }
    }

    public static class ArrayAccess implements ScalarFunction {
        public String eval(String[] array, int index) {
            return array[index - 1];
        }
    }

    public static class JsonbAccess implements ScalarFunction {
        static Gson gson = new Gson();

        public @DataTypeHint("JSONB") String eval(@DataTypeHint("JSONB") String json, int index) {
            if (json == null) {
                return null;
            }
            var array = gson.fromJson(json, Object[].class);
            if (index >= array.length || index < 0) {
                return null;
            }
            var obj = array[index];
            return gson.toJson(obj);
        }
    }

    public static class JsonbConcat implements ScalarFunction {
        public @DataTypeHint("JSONB") String eval(@DataTypeHint("JSONB[]") String[] jsons) {
            if (jsons == null) {
                return null;
            }
            return "[" + String.join(",", jsons) + "]";
        }
    }

    public static class JsonbArrayIdentity implements ScalarFunction {
        public @DataTypeHint("JSONB[]") String[] eval(@DataTypeHint("JSONB[]") String[] jsons) {
            return jsons;
        }
    }

    public static class JsonbArrayStructIdentity implements ScalarFunction {
        public static class Row {
            public @DataTypeHint("JSONB[]") String[] v;
            public int len;
        }

        public Row eval(Row s) {
            return s;
        }
    }

    public static class ReturnAll implements ScalarFunction {
        public static class Row {
            public Boolean bool;
            public Short i16;
            public Integer i32;
            public Long i64;
            public Float f32;
            public Double f64;
            public BigDecimal decimal;
            public LocalDate date;
            public LocalTime time;
            public LocalDateTime timestamp;
            public PeriodDuration interval;
            public String str;
            public byte[] bytes;
            public @DataTypeHint("JSONB") String jsonb;
            public Struct struct;
        }

        public static class Struct {
            public Integer f1;
            public Integer f2;

            public String toString() {
                return String.format("(%d, %d)", f1, f2);
            }
        }

        public Row eval(
                Boolean bool,
                Short i16,
                Integer i32,
                Long i64,
                Float f32,
                Double f64,
                BigDecimal decimal,
                LocalDate date,
                LocalTime time,
                LocalDateTime timestamp,
                PeriodDuration interval,
                String str,
                byte[] bytes,
                @DataTypeHint("JSONB") String jsonb,
                Struct struct) {
            var row = new Row();
            row.bool = bool;
            row.i16 = i16;
            row.i32 = i32;
            row.i64 = i64;
            row.f32 = f32;
            row.f64 = f64;
            row.decimal = decimal;
            row.date = date;
            row.time = time;
            row.timestamp = timestamp;
            row.interval = interval;
            row.str = str;
            row.bytes = bytes;
            row.jsonb = jsonb;
            row.struct = struct;
            return row;
        }
    }

    public static class ReturnAllArrays implements ScalarFunction {
        public static class Row {
            public Boolean[] bool;
            public Short[] i16;
            public Integer[] i32;
            public Long[] i64;
            public Float[] f32;
            public Double[] f64;
            public BigDecimal[] decimal;
            public LocalDate[] date;
            public LocalTime[] time;
            public LocalDateTime[] timestamp;
            public PeriodDuration[] interval;
            public String[] str;
            public byte[][] bytes;
            public @DataTypeHint("JSONB[]") String[] jsonb;
            public Struct[] struct;
        }

        public static class Struct {
            public Integer f1;
            public Integer f2;

            public String toString() {
                return String.format("(%d, %d)", f1, f2);
            }
        }

        public Row eval(
                Boolean[] bool,
                Short[] i16,
                Integer[] i32,
                Long[] i64,
                Float[] f32,
                Double[] f64,
                BigDecimal[] decimal,
                LocalDate[] date,
                LocalTime[] time,
                LocalDateTime[] timestamp,
                PeriodDuration[] interval,
                String[] str,
                byte[][] bytes,
                @DataTypeHint("JSONB[]") String[] jsonb,
                Struct[] struct) {
            var row = new Row();
            row.bool = bool;
            row.i16 = i16;
            row.i32 = i32;
            row.i64 = i64;
            row.f32 = f32;
            row.f64 = f64;
            row.decimal = decimal;
            row.date = date;
            row.time = time;
            row.timestamp = timestamp;
            row.interval = interval;
            row.str = str;
            row.bytes = bytes;
            row.jsonb = jsonb;
            row.struct = struct;
            return row;
        }
    }

    public static class Series implements TableFunction {
        public Iterator<Integer> eval(int n) {
            return IntStream.range(0, n).iterator();
        }
    }

    public static class Split implements TableFunction {
        public static class Row {
            public String word;
            public int length;
        }

        public Iterator<Row> eval(String str) {
            return Stream.of(str.split(" "))
                    .map(
                            s -> {
                                Row row = new Row();
                                row.word = s;
                                row.length = s.length();
                                return row;
                            })
                    .iterator();
        }
    }
}

```

## High-Level Overview

This file (`UdfExample.java`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 344
- Total characters: 11109
- Identifiers found: 72

### Extracted Identifiers

The following 72 identifiers were extracted from this file:

- `ArrayAccess`
- `BigDecimal`
- `BigInteger`
- `ByteBuffer`
- `DataTypeHint`
- `DecimalAdd`
- `ExtractTcpInfo`
- `FloatToDecimal`
- `Gcd`
- `Gcd3`
- `Gson`
- `HexToDec`
- `Int42`
- `IntStream`
- `InterruptedException`
- `JsonbAccess`
- `JsonbArrayIdentity`
- `JsonbArrayStructIdentity`
- `JsonbConcat`
- `LocalDate`
- `LocalDateTime`
- `LocalTime`
- `PeriodDuration`
- `ReturnAll`
- `ReturnAllArrays`
- `RisingWave`
- `Row`
- `ScalarFunction`
- `Series`
- `Sleep`
- `Split`
- `Struct`
- `TableFunction`
- `TcpPacketInfo`
- `UdfExample`
- `UdfServer`
- `add`
- `addFunction`
- `array_access`
- `awaitTermination`
- `catch`
- `decimal_add`
- `eval`
- `extract_tcp_info`
- `float_to_decimal`
- `format`
- `fromJson`
- `getInt`
- `getShort`
- `hex_to_dec`

_(... and 22 more)_

## Code Structure

### Functions/Methods (113 found)

- `0()`
- `main()`
- `try()`
- `UdfServer()`
- `addFunction()`
- `Int42()`
- `addFunction()`
- `FloatToDecimal()`
- `addFunction()`
- `Sleep()`
- `addFunction()`
- `Gcd()`
- `addFunction()`
- `Gcd3()`
- `addFunction()`
- `ExtractTcpInfo()`
- `addFunction()`
- `HexToDec()`
- `addFunction()`
- `DecimalAdd()`
- `addFunction()`
- `ArrayAccess()`
- `addFunction()`
- `JsonbAccess()`
- `addFunction()`
- `JsonbConcat()`
- `addFunction()`
- `JsonbArrayIdentity()`
- `addFunction()`
- `JsonbArrayStructIdentity()`

_(... and 83 more)_

### Types/Classes (25 found)

- `UdfExample`
- `Int42`
- `FloatToDecimal`
- `Sleep`
- `Gcd`
- `Gcd3`
- `ExtractTcpInfo`
- `TcpPacketInfo`
- `HexToDec`
- `DecimalAdd`
- `ArrayAccess`
- `JsonbAccess`
- `JsonbConcat`
- `JsonbArrayIdentity`
- `JsonbArrayStructIdentity`
- `Row`
- `ReturnAll`
- `Row`
- `Struct`
- `ReturnAllArrays`

_(... and 5 more)_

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
