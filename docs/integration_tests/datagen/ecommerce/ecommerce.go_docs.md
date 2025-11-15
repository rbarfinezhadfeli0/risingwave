# Documentation: ecommerce.go

## File Metadata
- **Path:** `integration_tests/datagen/ecommerce/ecommerce.go`
- **Type:** .go
- **Size:** 3508 characters, 156 lines
- **Language:** GO

## Original Source

```go
package ecommerce

import (
	"context"
	"datagen/gen"
	"datagen/sink"
	"encoding/json"
	"fmt"
	"math/rand"
	"time"

	"github.com/brianvoe/gofakeit/v6"
)

// The order details.
type orderEvent struct {
	sink.BaseSinkRecord

	OrderId        int64   `json:"order_id"`
	ItemId         int64   `json:"item_id"`
	ItemPrice      float64 `json:"item_price"`
	EventTimestamp string  `json:"event_timestamp"`
}

func (r *orderEvent) Topic() string {
	return "order_events"
}

func (r *orderEvent) Key() string {
	return fmt.Sprint(r.OrderId)
}

func (r *orderEvent) ToPostgresSql() string {
	return fmt.Sprintf(`INSERT INTO %s
(order_id, item_id, item_price, event_timestamp)
values ('%d', '%d', %f, '%s')`,
		"order_events", r.OrderId, r.ItemId, r.ItemPrice, r.EventTimestamp)
}

func (r *orderEvent) ToJson() []byte {
	data, _ := json.Marshal(r)
	return data
}

// Each order/trade will be composed of two events:
// An 'order_created' event and a 'parcel_shipped' event.
type parcelEvent struct {
	sink.BaseSinkRecord

	OrderId        int64  `json:"order_id"`
	EventTimestamp string `json:"event_timestamp"`
	EventType      string `json:"event_type"`
}

func (r *parcelEvent) Topic() string {
	return "parcel_events"
}

func (r *parcelEvent) Key() string {
	return fmt.Sprint(r.OrderId)
}

func (r *parcelEvent) ToPostgresSql() string {
	return fmt.Sprintf(`INSERT INTO %s
(order_id, event_timestamp, event_type)
values ('%d', '%s', '%s')`,
		"parcel_events", r.OrderId, r.EventTimestamp, r.EventType)
}

func (r *parcelEvent) ToJson() []byte {
	data, _ := json.Marshal(r)
	return data
}

type ecommerceGen struct {
	faker *gofakeit.Faker

	// We simply model orders as a sliding window. `seqOrderId` advances as new orders are created.
	// `seqShipId` is always smaller than `seqOrderId` and is advanced when a new order is shipped.
	seqOrderId int64
	seqShipId  int64

	// Item ID -> Item Price
	items []float64
}

func NewEcommerceGen() gen.LoadGenerator {
	const numItems = 1000
	items := make([]float64, numItems)
	for i := 0; i < numItems; i++ {
		items[i] = gofakeit.Float64Range(0, 10000)
	}
	return &ecommerceGen{
		faker:      gofakeit.New(0),
		seqOrderId: 0,
		seqShipId:  0,
		items:      items,
	}
}

func (g *ecommerceGen) KafkaTopics() []string {
	return []string{"order_events", "parcel_events"}
}

func (g *ecommerceGen) generate() []sink.SinkRecord {
	ts := time.Now().Format(gen.RwTimestampNaiveLayout)

	if g.faker.Bool() && g.seqShipId >= g.seqOrderId {
		// New order.
		g.seqOrderId++
		itemsNum := g.faker.IntRange(1, 4)
		orders := make([]sink.SinkRecord, itemsNum)
		for i := 0; i < itemsNum; i++ {
			itemId := rand.Intn(len(g.items))
			itemPrice := g.items[itemId]
			orders[i] = &orderEvent{
				OrderId:        g.seqOrderId,
				ItemId:         int64(itemId),
				ItemPrice:      itemPrice,
				EventTimestamp: ts,
			}
		}
		var records []sink.SinkRecord
		records = append(records, orders...)
		records = append(records, &parcelEvent{
			OrderId:        g.seqOrderId,
			EventTimestamp: ts,
			EventType:      "order_created",
		})
		return records
	} else {
		// Ship order.
		g.seqShipId++
		return []sink.SinkRecord{
			&parcelEvent{
				OrderId:        g.seqShipId,
				EventType:      "parcel_shipped",
				EventTimestamp: ts,
			},
		}
	}
}

func (g *ecommerceGen) Load(ctx context.Context, outCh chan<- sink.SinkRecord) {
	for {
		records := g.generate()
		for _, record := range records {
			select {
			case <-ctx.Done():
				return
			case outCh <- record:
			}
		}
	}
}

```

## High-Level Overview

This file (`ecommerce.go`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 156
- Total characters: 3508
- Identifiers found: 47

### Extracted Identifiers

The following 47 identifiers were extracted from this file:

- `BaseSinkRecord`
- `Bool`
- `Done`
- `EventTimestamp`
- `EventType`
- `Float64Range`
- `Format`
- `IntRange`
- `Intn`
- `ItemId`
- `ItemPrice`
- `KafkaTopics`
- `Key`
- `Load`
- `LoadGenerator`
- `Marshal`
- `New`
- `NewEcommerceGen`
- `Now`
- `OrderId`
- `RwTimestampNaiveLayout`
- `SinkRecord`
- `Sprint`
- `Sprintf`
- `ToJson`
- `ToPostgresSql`
- `Topic`
- `append`
- `ecommerceGen`
- `event_timestamp`
- `event_type`
- `func`
- `generate`
- `import`
- `int64`
- `item_id`
- `item_price`
- `len`
- `make`
- `orderEvent`
- `order_created`
- `order_events`
- `order_id`
- `parcelEvent`
- `parcel_events`
- `parcel_shipped`
- `values`

## Code Structure

### Functions/Methods (12 found)

- `Topic()`
- `Key()`
- `ToPostgresSql()`
- `ToJson()`
- `Topic()`
- `Key()`
- `ToPostgresSql()`
- `ToJson()`
- `NewEcommerceGen()`
- `KafkaTopics()`
- `generate()`
- `Load()`

### Types/Classes (3 found)

- `orderEvent`
- `parcelEvent`
- `ecommerceGen`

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
