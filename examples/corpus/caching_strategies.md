# High-Throughput Caching Patterns & Failure Modes

## Cache-Aside vs Write-Through
In the cache-aside (lazy loading) pattern, the application queries Redis first; on a cache miss, it reads from the primary database and populates the cache with a TTL. Cache-aside keeps memory focused on hot keys and survives cache outages gracefully. In write-through caching, writes update the cache and database synchronously, guaranteeing read-after-write consistency at the cost of higher write latency.

## Cache Stampede (Thundering Herd)
When a popular hot key expires simultaneously under heavy traffic, hundreds of concurrent requests miss the cache and hammer the underlying database at once—a cache stampede. Mitigations include singleflight request coalescing (mutex locks per key), probabilistic early expiration (XFetch), and background refresh workers.

## Cache Penetration and Avalanche
Cache penetration occurs when attackers or buggy clients query nonexistent keys repeatedly, bypassing the cache every time; storing short-TTL negative null entries or fronting lookups with a Bloom filter blocks these queries. Cache avalanche happens when thousands of keys share the exact same expiration timestamp; adding random TTL jitter (e.g., +/- 15%) spreads refresh load smoothly over time.
