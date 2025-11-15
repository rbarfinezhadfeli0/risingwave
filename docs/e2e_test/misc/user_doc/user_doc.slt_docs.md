# Documentation: user_doc.slt

## File Metadata
- **Path:** `e2e_test/misc/user_doc/user_doc.slt`
- **Type:** .slt
- **Size:** 5508 characters, 236 lines
- **Language:** SLT

## Original Source

```slt
# Examples in Get started

statement ok
drop table if exists taxi_trips;

statement ok
CREATE TABLE taxi_trips (trip_id int, taxi_id int, completed_at timestamp, distance double precision, duration double precision);

statement ok
INSERT INTO taxi_trips VALUES (1, 1001, '2022-07-01 22:00:00', 4, 6), (2, 1002, '2022-07-01 22:01:00', 6, 9);

statement ok
CREATE MATERIALIZED VIEW mv_avg_speed
AS
    SELECT COUNT(trip_id) as no_of_trips,
    SUM(distance) as total_distance,
    SUM(duration) as total_duration,
    SUM(distance) / SUM(duration) as avg_speed
    FROM taxi_trips;

statement ok
SELECT * FROM mv_avg_speed;

statement ok
INSERT INTO taxi_trips VALUES (3, 1003, '2022-07-01 22:02:00', 3, 5);

statement ok
SELECT * FROM mv_avg_speed;

statement ok
drop materialized view mv_avg_speed;

statement ok
drop table taxi_trips;


# Examples in "Array"

statement ok
drop table if exists taxi;

statement ok
CREATE TABLE taxi (
        taxi_id VARCHAR,
        trip_id VARCHAR[],
        plate VARCHAR,
        company VARCHAR,
        license_expiration_date DATE,
        licensed_to VARCHAR
    );

statement ok
INSERT INTO taxi VALUES
        (
            '1001',
            ARRAY['ABCD1234', 'ABCD1235', 'ABCD1236', 'ABCD1237'],
            'N5432N',
            'FAST TAXI',
            '2030-12-31',
            'DAVID WANG'
        );

statement ok
SELECT trip_id[1]
FROM taxi;

statement ok
SELECT unnest(array[1,2,3,4]);

statement ok
drop table taxi;


# Examples in "Struct"

statement ok
drop table if exists x;

statement ok
drop table if exists y;

statement ok
drop table if exists trip;

statement ok
CREATE TABLE x (a struct <b integer, c integer>, d integer);

statement ok
CREATE TABLE y (a struct <b struct<c integer>, d integer>, e varchar);

statement ok
INSERT INTO x VALUES (ROW(3, 4), 5);

statement ok
INSERT INTO y VALUES (ROW(ROW(6), 7), 8);

statement ok
SELECT (a).b, d FROM x;

statement ok
SELECT ((a).b).c, e FROM y;

statement ok
CREATE TABLE trip (
        id VARCHAR,
        started_at TIMESTAMP,
        completed_at TIMESTAMP,
        distance DOUBLE PRECISION,
        fare STRUCT <
            initial_charge DOUBLE PRECISION,
            subsequent_charge DOUBLE PRECISION,
            surcharge DOUBLE PRECISION,
            tolls DOUBLE PRECISION
            >
        );

statement ok
INSERT INTO trip VALUES
        (
            '1234ABCD',
            '2022-07-28 11:04:05',
            '2022-07-28 11:15:22',
            6.1,
            ROW(1.0, 4.0, 1.5, 2.0)
        );

statement ok
SELECT id, (fare).initial_charge FROM trip;


statement ok
drop table x;

statement ok
drop table y;

statement ok
drop table trip;

statement ok
FLUSH;


# Examples in “Time window functions"

statement ok
drop table if exists taxi_trips;

statement ok
create table taxi_trips (trip_id varchar, taxi_id varchar, completed_at timestamp, distance double precision, duration double precision);

statement ok
insert into taxi_trips values
(1, 1001, '2022-07-01 22:00:00', 4, 6),
(2, 1002, '2022-07-01 22:01:00', 6, 9),
(3, 1003, '2022-07-01 22:02:00', 3, 5),
(4, 1004, '2022-07-01 22:03:00', 7, 15),
(5, 1005, '2022-07-01 22:05:00', 2, 4),
(6, 1006, '2022-07-01 22:05:30', 8, 17);

statement ok
SELECT trip_id, taxi_id, completed_at, window_start, window_end
FROM TUMBLE (taxi_trips, completed_at, INTERVAL '2 MINUTES');

statement ok
SELECT trip_id, taxi_id, completed_at, window_start, window_end
FROM HOP (taxi_trips, completed_at, INTERVAL '1 MINUTE', INTERVAL '2 MINUTES')
ORDER BY window_start;

statement ok
SELECT window_start, window_end, count(trip_id) as no_of_trips, sum(distance) as total_distance
FROM TUMBLE (taxi_trips, completed_at, INTERVAL '2 MINUTES')
GROUP BY window_start, window_end
ORDER BY window_start ASC;

statement ok
SELECT window_start, window_end, count(trip_id) as no_of_trips, sum(distance) as total_distance
FROM HOP (taxi_trips, completed_at, INTERVAL '1 MINUTES', INTERVAL '2 MINUTES')
GROUP BY window_start, window_end
ORDER BY window_start ASC;


statement ok
drop table if exists taxi_simple;

statement ok
create table taxi_simple (taxi_id varchar, company varchar);

statement ok
insert into taxi_simple values
(1001, 'SAFE TAXI'),
(1002, 'SUPER TAXI'),
(1003, 'FAST TAXI'),
(1004, 'BEST TAXI'),
(1005, 'WEST TAXI'),
(1006, 'EAST TAXI');

statement ok
drop table if exists taxi_fare;

statement ok
CREATE TABLE taxi_fare (trip_id VARCHAR, completed_at TIMESTAMP, total_fare DOUBLE PRECISION, payment_status VARCHAR);

statement ok
INSERT INTO taxi_fare VALUES
(1, '2022-07-01 22:00:00', 8, 'COMPLETED'),
(2, '2022-07-01 22:01:00', 12, 'PROCESSING'),
(3, '2022-07-01 22:02:10', 5, 'COMPLETED'),
(4, '2022-07-01 22:03:00', 15, 'COMPLETED'),
(5, '2022-07-01 22:06:00', 5, 'REJECTED'),
(6, '2022-07-01 22:06:00', 20, 'COMPLETED');

statement ok
SELECT trip.window_start, trip.window_end, trip.distance, taxi_simple.company
FROM TUMBLE (taxi_trips, completed_at, INTERVAL '2 MINUTES') as trip
JOIN taxi_simple
ON trip.taxi_id = taxi_simple.taxi_id
ORDER BY trip.window_start ASC;

statement ok
SELECT trip.window_start, trip.window_end, trip.distance, fare.total_fare, fare.payment_status
FROM TUMBLE (taxi_trips, completed_at, INTERVAL '2 MINUTES') as trip
JOIN TUMBLE (taxi_fare, completed_at, INTERVAL '2 MINUTES') as fare
ON trip.trip_id = fare.trip_id AND trip.window_start = fare.window_start
ORDER BY trip.window_start ASC;

statement ok
drop table taxi_trips;

statement ok
drop table taxi_simple;



statement ok
FLUSH;
```

## High-Level Overview

This file (`user_doc.slt`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 236
- Total characters: 5508
- Identifiers found: 33

### Extracted Identifiers

The following 33 identifiers were extracted from this file:

- `COUNT`
- `HOP`
- `ROW`
- `SELECT`
- `SUM`
- `TUMBLE`
- `VALUES`
- `avg_speed`
- `completed_at`
- `count`
- `initial_charge`
- `license_expiration_date`
- `licensed_to`
- `mv_avg_speed`
- `no_of_trips`
- `payment_status`
- `started_at`
- `subsequent_charge`
- `sum`
- `taxi`
- `taxi_fare`
- `taxi_id`
- `taxi_simple`
- `taxi_trips`
- `total_distance`
- `total_duration`
- `total_fare`
- `trip`
- `trip_id`
- `unnest`
- `values`
- `window_end`
- `window_start`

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
