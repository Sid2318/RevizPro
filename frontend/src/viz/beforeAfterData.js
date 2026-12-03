// Animated "before → after" architecture stories, keyed by System Design topic id.
// Each side: { title, nodes:[{icon,label,tag?,hot?}], note }.  hot:true = overloaded / failing.
export default {
  scaling: {
    before: { title: 'One box, growing users', nodes: [
      { icon: '👥', label: 'Users', tag: '1M' },
      { icon: '🖥️', label: 'Web + DB', tag: '100% CPU', hot: true },
    ], note: 'One server does everything and buckles under load — and it is a single point of failure.' },
    after: { title: 'Scaled out', nodes: [
      { icon: '👥', label: 'Users' },
      { icon: '⚖️', label: 'Load balancer' },
      { icon: '🖥️', label: 'Web ×4', tag: 'stateless' },
      { icon: '🗄️', label: 'Database' },
    ], note: 'A stateless web tier scales out behind a load balancer; add or remove servers on demand.' },
  },
  'load-balancing': {
    before: { title: 'Direct to one server', nodes: [
      { icon: '👥', label: 'Clients' },
      { icon: '🖥️', label: 'Server', tag: 'overloaded', hot: true },
    ], note: 'Everyone hits one machine; if it dies or saturates, every user is down.' },
    after: { title: 'Balanced pool', nodes: [
      { icon: '👥', label: 'Clients' },
      { icon: '⚖️', label: 'LB', tag: 'health checks' },
      { icon: '🖥️', label: 'A / B / C' },
    ], note: 'The LB spreads traffic across healthy servers and bypasses any that fail.' },
  },
  caching: {
    before: { title: 'Every read hits the DB', nodes: [
      { icon: '👥', label: 'Reads', tag: '10k/s' },
      { icon: '🗄️', label: 'Database', tag: 'slow', hot: true },
    ], note: 'Every request recomputes and re-reads from the database — slow and expensive.' },
    after: { title: 'Cache in front', nodes: [
      { icon: '👥', label: 'Reads' },
      { icon: '⚡', label: 'Cache', tag: '95% hits' },
      { icon: '🗄️', label: 'Database', tag: '5%' },
    ], note: 'The cache serves hot data in ~1 ms; database load drops roughly 20×.' },
  },
  databases: {
    before: { title: 'Single database', nodes: [
      { icon: '✍️', label: 'Reads + writes' },
      { icon: '🗄️', label: 'One DB', tag: 'all data', hot: true },
    ], note: 'One database handles every read and write and must hold all the data on one machine.' },
    after: { title: 'Replicas + shards', nodes: [
      { icon: '✍️', label: 'Writes' },
      { icon: '🗄️', label: 'Primary' },
      { icon: '📖', label: 'Replicas ×3', tag: 'reads' },
      { icon: '🧩', label: 'Shards' },
    ], note: 'Reads spread across replicas; data is split across shards so it fits and scales.' },
  },
  'consistent-hashing': {
    before: { title: 'hash(key) % N', nodes: [
      { icon: '🔑', label: 'Keys' },
      { icon: '🧮', label: 'mod N' },
      { icon: '💥', label: 'Add 1 node', tag: '~all remap', hot: true },
    ], note: 'Changing the server count reshuffles almost every key — the cache goes cold at once.' },
    after: { title: 'Hash ring', nodes: [
      { icon: '🔑', label: 'Keys' },
      { icon: '⭕', label: 'Hash ring' },
      { icon: '➕', label: 'Add node', tag: '~1/N move' },
    ], note: 'Only a small slice of keys moves to the new node; the rest stay warm.' },
  },
  cap: {
    before: { title: 'Partition, writes everywhere', nodes: [
      { icon: '🅰️', label: 'Node A', tag: 'accepts' },
      { icon: '✂️', label: 'Partition', hot: true },
      { icon: '🅱️', label: 'Node B', tag: 'accepts' },
    ], note: 'During a network split, blindly accepting writes on both sides creates conflicting data.' },
    after: { title: 'Pick CP or AP', nodes: [
      { icon: '🅰️', label: 'Majority', tag: 'serves' },
      { icon: '✂️', label: 'Partition' },
      { icon: '🅱️', label: 'Minority', tag: 'rejects / syncs' },
    ], note: 'Choose consistency (minority rejects) or availability (accept and reconcile) — a deliberate trade-off.' },
  },
  queues: {
    before: { title: 'Synchronous work', nodes: [
      { icon: '📥', label: 'API' },
      { icon: '🛠️', label: 'Worker', tag: 'slow', hot: true },
      { icon: '🗄️', label: 'DB' },
    ], note: 'The API waits for slow work inline; a traffic spike overwhelms the whole chain.' },
    after: { title: 'Async via a queue', nodes: [
      { icon: '📥', label: 'API', tag: 'instant 202' },
      { icon: '📨', label: 'Queue' },
      { icon: '🛠️', label: 'Workers ×N' },
      { icon: '🗄️', label: 'DB' },
    ], note: 'The queue buffers bursts; workers drain at a safe rate and the API responds immediately.' },
  },
  'rate-limiting': {
    before: { title: 'Unprotected API', nodes: [
      { icon: '🤖', label: 'Flood', tag: '10k/s' },
      { icon: '🚪', label: 'API', tag: 'swamped', hot: true },
    ], note: 'With no limiter, bursts and abusive clients swamp the service for everyone.' },
    after: { title: 'Token bucket in front', nodes: [
      { icon: '🤖', label: 'Requests' },
      { icon: '🪙', label: 'Token bucket' },
      { icon: '🚪', label: 'API', tag: 'or 429' },
    ], note: 'Excess requests get 429 Too Many Requests; the API stays healthy under its quota.' },
  },
  cdn: {
    before: { title: 'Origin serves the world', nodes: [
      { icon: '🌏', label: 'Global users' },
      { icon: '🗽', label: 'Origin', tag: '~200 ms', hot: true },
    ], note: 'Every user downloads from one region, so far-away users wait and the origin takes all the load.' },
    after: { title: 'Edges serve locally', nodes: [
      { icon: '🌏', label: 'Users' },
      { icon: '📍', label: 'Nearby edge', tag: '~12 ms' },
      { icon: '🗽', label: 'Origin', tag: 'misses only' },
    ], note: 'Edges cache copies near users; latency and origin load both drop sharply.' },
  },
  dns: {
    before: { title: 'Cold: nothing cached', nodes: [
      { icon: '👤', label: 'Browser' },
      { icon: '🧭', label: 'Resolver' },
      { icon: '🌐', label: 'Root' },
      { icon: '🏢', label: 'TLD' },
      { icon: '📖', label: 'Authoritative', hot: true },
    ], note: 'A first lookup walks the whole hierarchy to find the IP — several round trips.' },
    after: { title: 'Warm: cached by TTL', nodes: [
      { icon: '👤', label: 'Browser', tag: 'cache hit' },
      { icon: '🎯', label: 'IP', tag: '~0 ms' },
    ], note: 'Every step caches the answer for its TTL, so later lookups skip straight to the IP.' },
  },
  'api-design': {
    before: { title: 'Offset pagination', nodes: [
      { icon: '📄', label: 'page=1' },
      { icon: '📄', label: 'page=2' },
      { icon: '🔁', label: 'Item inserted', tag: 'duplicate!', hot: true },
    ], note: 'When new data arrives, everything shifts down and offset pages re-show or skip rows.' },
    after: { title: 'Cursor pagination', nodes: [
      { icon: '📄', label: 'first page' },
      { icon: '🔖', label: 'after=id' },
      { icon: '✅', label: 'stable', tag: 'no dup/skip' },
    ], note: 'A cursor remembers the last id, so pages stay stable and stay fast on large data.' },
  },
  'sql-nosql': {
    before: { title: 'Unindexed query', nodes: [
      { icon: '🔎', label: 'WHERE id=…' },
      { icon: '🗄️', label: 'Full scan', tag: '1M rows', hot: true },
    ], note: 'Without an index the database reads every row to find a match — O(n).' },
    after: { title: 'B-tree index', nodes: [
      { icon: '🔎', label: 'WHERE id=…' },
      { icon: '🌳', label: 'B-tree' },
      { icon: '🎯', label: 'Row', tag: '~20 reads' },
    ], note: 'The index turns the lookup into O(log n) — a few reads instead of a million.' },
  },
  realtime: {
    before: { title: 'Short polling', nodes: [
      { icon: '📱', label: 'Client' },
      { icon: '🔁', label: 'Poll /5 s', tag: 'mostly empty', hot: true },
      { icon: '🖥️', label: 'Server' },
    ], note: 'The client repeatedly asks "anything new?" — wasteful, and updates still arrive late.' },
    after: { title: 'WebSocket / SSE', nodes: [
      { icon: '📱', label: 'Client' },
      { icon: '🔌', label: 'Open connection' },
      { icon: '🖥️', label: 'Server', tag: 'pushes' },
    ], note: 'One persistent connection lets the server push updates the instant they happen.' },
  },
  resilience: {
    before: { title: 'No circuit breaker', nodes: [
      { icon: '🧩', label: 'Service A' },
      { icon: '🔁', label: 'Retries pile up', hot: true },
      { icon: '❌', label: 'Service B down' },
    ], note: 'A failing dependency plus blind retries drags the healthy caller down too — a cascade.' },
    after: { title: 'Breaker + fallback', nodes: [
      { icon: '🧩', label: 'Service A' },
      { icon: '🔌', label: 'Circuit breaker', tag: 'fail fast' },
      { icon: '🛟', label: 'Fallback' },
    ], note: 'The breaker opens, serves a fallback instantly, and gives Service B room to recover.' },
  },
  microservices: {
    before: { title: 'Monolith', nodes: [
      { icon: '👥', label: 'Clients' },
      { icon: '🏢', label: 'One app', tag: 'auth+orders+pay', hot: true },
    ], note: 'Every change redeploys the whole app, and you can only scale it as one block.' },
    after: { title: 'Gateway + services', nodes: [
      { icon: '👥', label: 'Clients' },
      { icon: '🚪', label: 'Gateway' },
      { icon: '🔑', label: 'Auth' },
      { icon: '📦', label: 'Orders / Pay / Catalog' },
    ], note: 'Independent services deploy and scale separately behind one gateway.' },
  },
  'object-storage': {
    before: { title: 'Blobs in the database', nodes: [
      { icon: '🖼️', label: 'Images + video' },
      { icon: '🗄️', label: 'Database', tag: 'bloated', hot: true },
    ], note: 'Big binaries bloat the database, slow backups, and are expensive to serve.' },
    after: { title: 'Object store + metadata', nodes: [
      { icon: '🖼️', label: 'Upload' },
      { icon: '🪣', label: 'Object store', tag: '11 nines' },
      { icon: '🗄️', label: 'DB row', tag: 'owner, url' },
    ], note: 'The blob lives in cheap, durable object storage; the DB keeps only a tiny metadata row.' },
  },
  observability: {
    before: { title: 'Flying blind', nodes: [
      { icon: '🐌', label: '"It is slow"' },
      { icon: '🤷', label: 'No signals', hot: true },
    ], note: 'With no metrics, logs or traces, a slow or failing request is pure guesswork.' },
    after: { title: 'Three pillars', nodes: [
      { icon: '📊', label: 'Metrics', tag: 'p99' },
      { icon: '📜', label: 'Logs' },
      { icon: '🧵', label: 'Traces' },
      { icon: '🎯', label: 'Slow span' },
    ], note: 'Metrics, logs and traces together point straight at the bottleneck service.' },
  },
  probabilistic: {
    before: { title: 'Check the DB every time', nodes: [
      { icon: '🔎', label: 'Exists?' },
      { icon: '🗄️', label: 'Database', tag: 'most miss', hot: true },
    ], note: 'Every existence check hits the database — even for items that were never stored.' },
    after: { title: 'Bloom filter first', nodes: [
      { icon: '🔎', label: 'Exists?' },
      { icon: '🧪', label: 'Bloom filter', tag: 'in memory' },
      { icon: '🗄️', label: 'DB', tag: 'only maybes' },
    ], note: 'The Bloom filter rejects definite-misses in memory, so the DB sees far fewer lookups.' },
  },
};
