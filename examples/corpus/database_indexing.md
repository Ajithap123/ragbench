# Database Storage Engines: B-Trees vs LSM-Trees

## B-Tree Fundamentals
Relational databases like PostgreSQL and MySQL InnoDB rely on B+Tree indexes. B+Trees store keys in sorted fixed-size pages (typically 8KB or 16KB) on disk, keeping all row pointers or records in leaf pages linked sequentially. This structure guarantees O(log N) point lookups and fast range scans with predictable read latency.

## Write Amplification and WAL
Updating a B-Tree in place causes random disk I/O and page splits when leaf nodes overflow. To preserve durability without sacrificing crash recovery, engines first append mutations to a sequential Write-Ahead Log (WAL) before modifying dirty buffer pool pages asynchronously.

## LSM-Trees and Compaction
Log-Structured Merge-Trees (used in RocksDB, Cassandra, and LevelDB) optimize write-heavy workloads by buffering writes in an in-memory MemTable (often a red-black tree or skip list). Once full, the MemTable flushes sequentially to disk as an immutable Sorted String Table (SSTable). Background compaction merges overlapping SSTables across levels to reclaim tombstones and bound read amplification.

## Bloom Filters for Read Optimization
Because a key might reside in any SSTable level, naive LSM reads can inspect multiple files. LSM engines attach in-memory Bloom filters to each SSTable. A Bloom filter can definitively state that a key is absent from an SSTable with zero false negatives, eliminating unnecessary disk seeks on missing keys.
