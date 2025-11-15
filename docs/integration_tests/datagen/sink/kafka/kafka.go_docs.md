# Documentation: kafka.go

## File Metadata
- **Path:** `integration_tests/datagen/sink/kafka/kafka.go`
- **Type:** .go
- **Size:** 3326 characters, 144 lines
- **Language:** GO

## Original Source

```go
package kafka

import (
	"context"
	"datagen/sink"
	"fmt"
	"log"
	"strings"
	"time"

	"github.com/Shopify/sarama"
)

type KafkaConfig struct {
	Brokers string

	// Do not recreate the Kafka topic when it exists. The default value is false.
	// It can be enabled if datagen is not authorized to create topic.
	NoRecreateIfExists bool
}

type KafkaSink struct {
	admin  sarama.ClusterAdmin
	cfg    KafkaConfig
	client sarama.AsyncProducer
}

func newKafkaConfig() *sarama.Config {
	version, err := sarama.ParseKafkaVersion("1.1.1")
	if err != nil {
		panic(fmt.Sprintf("failed to parse Kafka version: %v", err))
	}
	config := sarama.NewConfig()
	config.Version = version
	config.Net.DialTimeout = 3 * time.Second
	config.Admin.Timeout = 5 * time.Second
	config.Producer.Timeout = 5 * time.Second
	return config
}

func OpenKafkaSink(ctx context.Context, cfg KafkaConfig) (*KafkaSink, error) {
	admin, err := sarama.NewClusterAdmin(strings.Split(cfg.Brokers, ","), newKafkaConfig())
	if err != nil {
		return nil, err
	}
	topics, err := admin.ListTopics()
	if err != nil {
		return nil, err
	}
	var topicNames []string
	for k := range topics {
		topicNames = append(topicNames, k)
	}
	log.Printf("Existing topics: %s", topicNames)
	client, err := sarama.NewAsyncProducer(strings.Split(cfg.Brokers, ","), newKafkaConfig())
	if err != nil {
		return nil, fmt.Errorf("NewAsyncProducer failed: %v", err)
	}
	p := &KafkaSink{
		admin:  admin,
		cfg:    cfg,
		client: client,
	}
	go func() {
		p.consumeSuccesses(ctx)
	}()
	return p, nil
}

func (p *KafkaSink) consumeSuccesses(ctx context.Context) {
	for {
		select {
		case <-ctx.Done():
			return
		case <-p.client.Successes():
		}
	}
}

func (p *KafkaSink) createRequiredTopics(admin sarama.ClusterAdmin, keys []string) error {
	topics, err := admin.ListTopics()
	if err != nil {
		return err
	}
	for _, t := range keys {
		if err := p.createTopic(admin, t, topics); err != nil {
			return err
		}
	}
	return nil
}

func (p *KafkaSink) createTopic(admin sarama.ClusterAdmin, key string, topics map[string]sarama.TopicDetail) error {
	_, exists := topics[key]
	if p.cfg.NoRecreateIfExists {
		if exists {
			// The topic already exists, and we don't want to recreate it.
			return nil
		} else {
			return fmt.Errorf("topic \"%s\" does not exist", key)
		}
	}
	if exists {
		// Recreate the topic if it exists.
		if err := admin.DeleteTopic(key); err != nil {
			log.Printf("Deleted an existing topic: %s", key)
			return err
		}
	}
	log.Printf("Creating topic: %s", key)
	return admin.CreateTopic(key, &sarama.TopicDetail{
		NumPartitions:     16,
		ReplicationFactor: 1,
	}, false)
}

func (p *KafkaSink) Prepare(topics []string) error {
	return p.createRequiredTopics(p.admin, topics)
}

func (p *KafkaSink) Close() error {
	p.client.AsyncClose()
	return nil
}

func (p *KafkaSink) WriteRecord(ctx context.Context, format string, record sink.SinkRecord) error {
	data := sink.Encode(record, format)
	msg := &sarama.ProducerMessage{}
	msg.Topic = record.Topic()
	msg.Key = sarama.StringEncoder(record.Key())
	msg.Value = sarama.ByteEncoder(data)
	select {
	case <-ctx.Done():
	case p.client.Input() <- msg:
	case err := <-p.client.Errors():
		log.Printf("failed to produce message: %s", err)
	}
	return nil
}

func (p *KafkaSink) Flush(ctx context.Context) error {
	return nil
}

```

## High-Level Overview

This file (`kafka.go`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 144
- Total characters: 3326
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `AsyncClose`
- `AsyncProducer`
- `ByteEncoder`
- `Close`
- `ClusterAdmin`
- `CreateTopic`
- `DeleteTopic`
- `DialTimeout`
- `Done`
- `Encode`
- `Errorf`
- `Errors`
- `Flush`
- `Input`
- `KafkaConfig`
- `KafkaSink`
- `Key`
- `ListTopics`
- `NewAsyncProducer`
- `NewClusterAdmin`
- `NewConfig`
- `NoRecreateIfExists`
- `NumPartitions`
- `OpenKafkaSink`
- `ParseKafkaVersion`
- `Prepare`
- `Printf`
- `ProducerMessage`
- `ReplicationFactor`
- `SinkRecord`
- `Split`
- `Sprintf`
- `StringEncoder`
- `Successes`
- `Topic`
- `TopicDetail`
- `WriteRecord`
- `append`
- `consumeSuccesses`
- `createRequiredTopics`
- `createTopic`
- `func`
- `import`
- `newKafkaConfig`
- `panic`

## Code Structure

### Functions/Methods (9 found)

- `newKafkaConfig()`
- `OpenKafkaSink()`
- `consumeSuccesses()`
- `createRequiredTopics()`
- `createTopic()`
- `Prepare()`
- `Close()`
- `WriteRecord()`
- `Flush()`

### Types/Classes (2 found)

- `KafkaConfig`
- `KafkaSink`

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
