# Kinesis, Firehose and MSK: who owns the consumer?

Field note, Dec 27, 2026.

The three AWS streaming services look interchangeable until you ask one question: who owns the consumer?

- **Kinesis Data Streams** is a log you read yourself. Shards set throughput, retention is yours to reason about, and your code owns checkpointing, replay and scaling consumers. Choose it when replay and custom processing matter.
- **Kinesis Data Firehose** is delivery, not processing. It buffers, optionally transforms, and lands data in S3, Redshift or OpenSearch. There is no consumer to own, which is the point. Choose it when the destination is the product.
- **Amazon MSK** is Kafka without the broker babysitting. Topics, partitions and consumer groups behave like Kafka because they are Kafka. Choose it when the ecosystem, existing Kafka clients, or Kafka semantics are the requirement.

Rule of thumb from today's drafting: if you want to reread the stream, it is a log problem. If you only want the data to arrive somewhere, it is a delivery problem. Picking Firehose for a replay problem, or hand-rolling consumers for a delivery problem, is where the cost hides.
