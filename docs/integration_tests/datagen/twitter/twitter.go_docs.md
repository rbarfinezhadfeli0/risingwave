# Documentation: twitter.go

## File Metadata
- **Path:** `integration_tests/datagen/twitter/twitter.go`
- **Type:** .go
- **Size:** 4220 characters, 177 lines
- **Language:** GO

## Original Source

```go
package twitter

import (
	"context"
	"datagen/gen"
	"datagen/sink"
	"datagen/twitter/proto"
	"encoding/json"
	"fmt"
	"math/rand"
	"time"

	"github.com/brianvoe/gofakeit/v6"
	protobuf "google.golang.org/protobuf/proto"
)

type tweetData struct {
	CreatedAt string `json:"created_at"`
	Id        string `json:"id"`
	Text      string `json:"text"`
	Lang      string `json:"lang"`
}

type twitterEvent struct {
	sink.BaseSinkRecord

	Data   tweetData   `json:"data"`
	Author twitterUser `json:"author"`
}

type twitterUser struct {
	CreatedAt string `json:"created_at"`
	Id        string `json:"id"`
	Name      string `json:"name"`
	UserName  string `json:"username"`
	Followers int    `json:"followers"`
}

// TODO(eric): Actually there are 2 topics here...
func (r *twitterEvent) Topic() string {
	return "twitter"
}

func (r *twitterEvent) Key() string {
	return r.Data.Id
}

func (r *twitterEvent) ToPostgresSql() string {
	return fmt.Sprintf("INSERT INTO tweet (created_at, id, text, lang, author_id) values ('%s', '%s', '%s', '%s', '%s'); INSERT INTO user (created_at, id, name, username, followers) values ('%s', '%s', '%s', '%s', %d);",
		r.Data.CreatedAt, r.Data.Id, r.Data.Text, r.Data.Lang, r.Author.Id,
		r.Author.CreatedAt, r.Author.Id, r.Author.Name, r.Author.UserName, r.Author.Followers,
	)
}

func (r *twitterEvent) ToJson() []byte {
	data, _ := json.Marshal(r)
	return data
}

func (r *twitterEvent) ToProtobuf() []byte {
	m := proto.Event{
		Data: &proto.TweetData{
			CreatedAt: r.Data.CreatedAt,
			Id:        r.Data.Id,
			Text:      r.Data.Text,
			Lang:      r.Data.Lang,
		},
		Author: &proto.User{
			CreatedAt: r.Author.CreatedAt,
			Id:        r.Author.Id,
			Name:      r.Author.Name,
			UserName:  r.Author.UserName,
			Followers: int64(r.Author.Followers),
		},
	}
	data, err := protobuf.Marshal(&m)
	if err != nil {
		panic(err)
	}
	return data
}

func (r *twitterEvent) ToAvro() []byte {
	obj := map[string]interface{}{
		"data": map[string]interface{}{
			"created_at": r.Data.CreatedAt,
			"id":         r.Data.Id,
			"text":       r.Data.Text,
			"lang":       r.Data.Lang,
		},
		"author": map[string]interface{}{
			"created_at": r.Author.CreatedAt,
			"id":         r.Author.Id,
			"name":       r.Author.Name,
			"username":   r.Author.UserName,
			"followers":  r.Author.Followers,
		},
	}
	binary, err := AvroCodec.BinaryFromNative(nil, obj)
	if err != nil {
		panic(err)
	}
	return binary
}

type twitterGen struct {
	faker *gofakeit.Faker
	users []*twitterUser
}

func NewTwitterGen() gen.LoadGenerator {
	faker := gofakeit.New(0)
	users := make(map[string]*twitterUser)
	for len(users) < 100000 {
		id := faker.DigitN(10)
		if _, ok := users[id]; !ok {
			endYear := time.Now().Year() - 1
			startYear := endYear - rand.Intn(8)

			endTime, _ := time.Parse("2006-01-01", fmt.Sprintf("%d-01-01", endYear))
			startTime, _ := time.Parse("2006-01-01", fmt.Sprintf("%d-01-01", startYear))
			users[id] = &twitterUser{
				CreatedAt: faker.DateRange(startTime, endTime).Format(gen.RwTimestamptzLayout),
				Id:        id,
				Name:      fmt.Sprintf("%s %s", faker.Name(), faker.Adverb()),
				UserName:  faker.Username(),
				Followers: gofakeit.IntRange(1, 100000),
			}
		}
	}
	usersList := []*twitterUser{}
	for _, u := range users {
		usersList = append(usersList, u)
	}
	return &twitterGen{
		faker: faker,
		users: usersList,
	}
}

func (t *twitterGen) generate() twitterEvent {
	id := t.faker.DigitN(19)
	author := t.users[rand.Intn(len(t.users))]

	wordsCnt := t.faker.IntRange(10, 20)
	hashTagsCnt := t.faker.IntRange(0, 2)
	hashTags := ""
	for i := 0; i < hashTagsCnt; i++ {
		hashTags += fmt.Sprintf("#%s ", t.faker.BuzzWord())
	}
	sentence := fmt.Sprintf("%s%s", hashTags, t.faker.Sentence(wordsCnt))
	return twitterEvent{
		Data: tweetData{
			Id:        id,
			CreatedAt: time.Now().Format(gen.RwTimestamptzLayout),
			Text:      sentence,
			Lang:      gofakeit.Language(),
		},
		Author: *author,
	}
}

func (t *twitterGen) KafkaTopics() []string {
	return []string{"twitter"}
}

func (t *twitterGen) Load(ctx context.Context, outCh chan<- sink.SinkRecord) {
	for {
		record := t.generate()
		select {
		case <-ctx.Done():
			return
		case outCh <- &record:
		}
	}
}

```

## High-Level Overview

This file (`twitter.go`) is part of the RisingWave repository.

## Detailed Analysis

### File Statistics
- Total lines: 177
- Total characters: 4220
- Identifiers found: 54

### Extracted Identifiers

The following 54 identifiers were extracted from this file:

- `Adverb`
- `AvroCodec`
- `BaseSinkRecord`
- `BinaryFromNative`
- `BuzzWord`
- `CreatedAt`
- `DateRange`
- `DigitN`
- `Done`
- `Format`
- `IntRange`
- `Intn`
- `KafkaTopics`
- `Key`
- `Language`
- `Load`
- `LoadGenerator`
- `Marshal`
- `Name`
- `New`
- `NewTwitterGen`
- `Now`
- `Parse`
- `RwTimestamptzLayout`
- `Sentence`
- `SinkRecord`
- `Sprintf`
- `TODO`
- `ToAvro`
- `ToJson`
- `ToPostgresSql`
- `ToProtobuf`
- `Topic`
- `TweetData`
- `UserName`
- `Username`
- `Year`
- `append`
- `author_id`
- `created_at`
- `func`
- `generate`
- `import`
- `int64`
- `len`
- `make`
- `panic`
- `tweet`
- `tweetData`
- `twitterEvent`

_(... and 4 more)_

## Code Structure

### Functions/Methods (10 found)

- `Topic()`
- `Key()`
- `ToPostgresSql()`
- `ToJson()`
- `ToProtobuf()`
- `ToAvro()`
- `NewTwitterGen()`
- `generate()`
- `KafkaTopics()`
- `Load()`

### Types/Classes (4 found)

- `tweetData`
- `twitterEvent`
- `twitterUser`
- `twitterGen`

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
