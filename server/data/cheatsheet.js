module.exports = {
  sections: [
    { title: '📈 Scaling', items: [['Vertical', 'Bigger machine; simple; has a ceiling; SPOF'], ['Horizontal', 'More machines; needs LB + stateless servers'], ['Stateless', 'Sessions in Redis/DB, not in server memory'], ['Estimation', 'DAU × actions ÷ 86,400 = QPS; peak ≈ 2× avg']] },
    { title: '⚖️ Load Balancing', items: [['Round robin', 'Take turns; simple'], ['Least connections', 'Best for uneven request cost'], ['IP hash', 'Sticky clients'], ['L4 vs L7', 'L4: IP/port. L7: HTTP-aware routing'], ['Health checks', 'Remove failed servers automatically']] },
    { title: '⚡ Caching', items: [['Cache-aside', 'Check cache → miss → DB → fill cache'], ['Write-through', 'Write cache + DB together; consistent, slower writes'], ['Write-back', 'Write cache, flush later; fast but risk of loss'], ['Eviction', 'LRU (default), LFU, FIFO'], ['Pitfalls', 'Stampede, stale data, hot keys → TTL + jitter + locks']] },
    { title: '🗄️ Databases', items: [['SQL', 'ACID, joins, structured'], ['NoSQL', 'Flexible, horizontal scale; KV / doc / wide-column / graph'], ['Replication', 'Primary writes, replicas read; failover'], ['Sharding', 'Split by shard key; watch hot shards + resharding'], ['Index', 'Faster reads, slower writes']] },
    { title: '🔄 Consistent Hashing', items: [['Why', 'Modulo remaps ~all keys on change'], ['Ring', 'Key → next server clockwise'], ['On change', 'Only ~K/N keys move'], ['Virtual nodes', 'Even load; weighted servers']] },
    { title: '🔺 CAP', items: [['C', 'Everyone sees latest write'], ['A', 'Every request gets a response'], ['P', 'Survives network partitions (mandatory)'], ['CP', 'Banks, ZooKeeper, HBase'], ['AP', 'Cassandra, DynamoDB, DNS'], ['Quorum', 'R + W > N ⇒ strong consistency']] },
    { title: '📬 Queues', items: [['Use for', 'Slow, bursty, or fan-out work'], ['Kafka', 'Log; high throughput; replay'], ['RabbitMQ/SQS', 'Task queues; routing; simple ops'], ['Delivery', 'At-least-once + idempotent consumers'], ['DLQ', 'Park poison messages']] },
    { title: '🚦 Rate Limiting', items: [['Token bucket', 'Allows bursts; refill at steady rate'], ['Leaking bucket', 'Smooth constant outflow'], ['Fixed window', 'Simple; boundary burst problem'], ['Sliding window', 'Accurate; more memory'], ['Response', 'HTTP 429 + Retry-After']] },
  ],
  latency: [
    ['L1 cache reference', '0.5 ns'], ['Main memory reference', '100 ns'], ['SSD random read', '~100 µs'], ['Send 1 KB over 1 Gbps', '~10 µs'], ['Round trip in same datacenter', '~0.5 ms'], ['Disk seek', '~10 ms'], ['Round trip CA → Netherlands', '~150 ms'],
  ],
  powers: [['2^10', '1 Thousand', '1 KB'], ['2^20', '1 Million', '1 MB'], ['2^30', '1 Billion', '1 GB'], ['2^40', '1 Trillion', '1 TB'], ['2^50', '1 Quadrillion', '1 PB']],
  framework: ['1. Clarify requirements and scope (functional + non-functional)', '2. Estimate scale (QPS, storage, bandwidth)', '3. Propose high-level design and get buy-in', '4. Deep dive on 1-2 components', '5. Discuss bottlenecks, trade-offs, failure modes, wrap up'],
  availability: [['99%', '3.65 days/year down'], ['99.9%', '8.76 hours/year'], ['99.99%', '52.6 minutes/year'], ['99.999%', '5.26 minutes/year']],
};
