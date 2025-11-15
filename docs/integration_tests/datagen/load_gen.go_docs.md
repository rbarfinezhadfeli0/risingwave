# Documentation: load_gen.go

## File Metadata
- **Path:** `integration_tests/datagen/load_gen.go`
- **Type:** .go
- **Size:** 4463 characters, 164 lines
- **Language:** GO

## Original Source

```go
package main

import (
	"context"
	"datagen/ad_click"
	"datagen/ad_ctr"
	"datagen/cdn_metrics"
	"datagen/clickstream"
	"datagen/compatible_data"
	"datagen/delivery"
	"datagen/ecommerce"
	"datagen/gen"
	"datagen/livestream"
	"datagen/nexmark"
	"datagen/sink"
	"datagen/sink/kafka"
	"datagen/sink/kinesis"
	"datagen/sink/mysql"
	"datagen/sink/nats"
	"datagen/sink/postgres"
	"datagen/sink/pulsar"
	"datagen/sink/s3"
	"datagen/twitter"
	"fmt"
	"log"
	"time"

	"go.uber.org/ratelimit"
)

func createSink(ctx context.Context, cfg gen.GeneratorConfig) (sink.Sink, error) {
	if cfg.Sink == "postgres" {
		return postgres.OpenPostgresSink(cfg.Postgres)
	} else if cfg.Sink == "mysql" {
		return mysql.OpenMysqlSink(cfg.Mysql)
	} else if cfg.Sink == "kafka" {
		return kafka.OpenKafkaSink(ctx, cfg.Kafka)
	} else if cfg.Sink == "pulsar" {
		return pulsar.OpenPulsarSink(ctx, cfg.Pulsar)
	} else if cfg.Sink == "kinesis" {
		return kinesis.OpenKinesisSink(cfg.Kinesis)
	} else if cfg.Sink == "s3" {
		return s3.OpenS3Sink(cfg.S3)
	} else if cfg.Sink == "nats" {
		return nats.OpenNatsSink(cfg.Nats)
	} else {
		return nil, fmt.Errorf("invalid sink type: %s", cfg.Sink)
	}
}

// newgen creates a new generator based on the given config.
func newGen(cfg gen.GeneratorConfig) (gen.LoadGenerator, error) {
	if cfg.Mode == "ad-click" {
		return ad_click.NewAdClickGen(), nil
	} else if cfg.Mode == "ad-ctr" {
		return ad_ctr.NewAdCtrGen(), nil
	} else if cfg.Mode == "twitter" {
		return twitter.NewTwitterGen(), nil
	} else if cfg.Mode == "cdn-metrics" {
		return cdn_metrics.NewCdnMetricsGen(cfg), nil
	} else if cfg.Mode == "clickstream" {
		return clickstream.NewClickStreamGen(), nil
	} else if cfg.Mode == "ecommerce" {
		return ecommerce.NewEcommerceGen(), nil
	} else if cfg.Mode == "delivery" {
		return delivery.NewOrderEventGen(cfg), nil
	} else if cfg.Mode == "livestream" || cfg.Mode == "superset" {
		return livestream.NewLiveStreamMetricsGen(cfg), nil
	} else if cfg.Mode == "nexmark" {
		return nexmark.NewNexmarkGen(cfg), nil
	} else if cfg.Mode == "compatible-data" {
		return compatible_data.NewCompatibleDataGen(), nil
	} else {
		return nil, fmt.Errorf("invalid mode: %s", cfg.Mode)
	}
}

// spawnGen spawns one or more goroutines to generate data and send it to outCh.
func spawnGen(ctx context.Context, cfg gen.GeneratorConfig, outCh chan<- sink.SinkRecord) (gen.LoadGenerator, error) {
	gen, err := newGen(cfg)
	if err != nil {
		return nil, err
	}
	go gen.Load(ctx, outCh)
	return gen, nil
}

// generateLoad generates data and sends it to the given sink.
func generateLoad(ctx context.Context, cfg gen.GeneratorConfig) error {
	sinkImpl, err := createSink(ctx, cfg)
	if err != nil {
		return err
	}
	defer func() {
		if err = sinkImpl.Close(); err != nil {
			log.Print(err)
		}
	}()

	outCh := make(chan sink.SinkRecord, 1000)
	gen, err := spawnGen(ctx, cfg, outCh)
	if err != nil {
		return err
	}

	err = sinkImpl.Prepare(gen.KafkaTopics())
	if err != nil {
		return err
	}

	count := int64(0)
	initTime := time.Now()
	prevTime := time.Now()
	ticker := time.NewTicker(time.Second)
	defer ticker.Stop()
	rl := ratelimit.New(cfg.Qps, ratelimit.WithoutSlack) // per second
	for {
		select {
		case <-ctx.Done():
			return nil
		case <-ticker.C:
			if time.Since(prevTime) >= 10*time.Second {
				log.Printf("Sent %d records in total (Elapsed: %s)", count, time.Since(initTime).String())
				prevTime = time.Now()

				// Flush the sink every 10 seconds.
				if err := sinkImpl.Flush(ctx); err != nil {
					return err
				}
			}
		case record := <-outCh:
			// Filter records if topic is specified
			if cfg.Topic != "" && record.Topic() != cfg.Topic {
				continue
			}
			if cfg.PrintInsert {
				fmt.Println(record.ToPostgresSql())
			}
			// Consume records from the channel and send to sink.
			if err := sinkImpl.WriteRecord(ctx, cfg.Format, record); err != nil {
				return err
			}
			_ = rl.Take()
			count++
			if time.Since(prevTime) >= 10*time.Second {
				log.Printf("Sent %d records in total (Elapsed: %s)", count, time.Since(initTime).String())
				prevTime = time.Now()

				// Flush the sink every 10 seconds.
				if err := sinkImpl.Flush(ctx); err != nil {
					return err
				}
			}
			if cfg.TotalEvents > 0 && count >= cfg.TotalEvents {
				if err := sinkImpl.Flush(ctx); err != nil {
					return err
				}
				log.Printf("Sent %d records in total (Elapsed: %s)", count, time.Since(initTime).String())
				return nil
			}
		}
	}
}

```

## High-Level Overview

This file (`load_gen.go`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 164
- Total characters: 4463
- Identifiers found: 56

### Extracted Identifiers

The following 56 identifiers were extracted from this file:

- `Close`
- `Done`
- `Errorf`
- `Flush`
- `GeneratorConfig`
- `KafkaTopics`
- `Load`
- `LoadGenerator`
- `New`
- `NewAdClickGen`
- `NewAdCtrGen`
- `NewCdnMetricsGen`
- `NewClickStreamGen`
- `NewCompatibleDataGen`
- `NewEcommerceGen`
- `NewLiveStreamMetricsGen`
- `NewNexmarkGen`
- `NewOrderEventGen`
- `NewTicker`
- `NewTwitterGen`
- `Now`
- `OpenKafkaSink`
- `OpenKinesisSink`
- `OpenMysqlSink`
- `OpenNatsSink`
- `OpenPostgresSink`
- `OpenPulsarSink`
- `OpenS3Sink`
- `Prepare`
- `Print`
- `PrintInsert`
- `Printf`
- `Println`
- `Since`
- `SinkRecord`
- `Stop`
- `String`
- `Take`
- `ToPostgresSql`
- `Topic`
- `TotalEvents`
- `WithoutSlack`
- `WriteRecord`
- `ad_click`
- `ad_ctr`
- `cdn_metrics`
- `compatible_data`
- `createSink`
- `func`
- `generateLoad`

_(... and 6 more)_

## Code Structure

### Functions/Methods (4 found)

- `createSink()`
- `newGen()`
- `spawnGen()`
- `generateLoad()`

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
