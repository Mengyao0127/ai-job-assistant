# mini-lsm-kv

A small key-value storage engine written from scratch in Java 17, following the design of a log-structured merge tree (LSM-tree). I built it to learn how databases such as LevelDB and RocksDB turn fast sequential writes into durable, queryable storage.

## Architecture

```
            put(key, value)                                get(key)
                  |                                            |
                  v                                            v
   1. append to write-ahead log (test.wal)       1. look up the MemTable
                  |                                            | miss
                  v                                            v
   2. insert into MemTable (sorted TreeMap)      2. ask the Bloom filter
                  |                                            | "might contain"
                  v  flush(path)                               v
   3. write all entries, in key order,          3. scan the SSTable file
      to an SSTable file; build a Bloom filter
      over the flushed keys; clear the MemTable

   recover(walPath): replay the WAL line by line to rebuild the MemTable after a crash
```

| Component | File | What it does |
| --- | --- | --- |
| MemTable | MemTable.java | In-memory write buffer backed by a TreeMap, so keys stay sorted and a flush writes them out in order. Also owns the read path, flush and recovery. |
| Write-ahead log | Wal.java | Appends every write as a key:value line before the MemTable is updated, so writes can be replayed after a crash. |
| SSTable | written by MemTable.flush | A sorted, immutable text file of key:value lines on disk. |
| Bloom filter | BloomFilter.java | A bit array with two hash functions. It answers "definitely not present" or "might be present", which lets the get method skip the disk scan for missing keys. |
| Benchmark | Main.java | Measures write throughput: 3 runs of 100,000 writes each. |

## Build and run

Requires JDK 17.

With Maven:

```bash
mvn compile
java -cp target/classes com.luna.kv.Main
```

Without Maven:

```bash
javac -d out src/main/java/com/luna/kv/*.java
java -cp out com.luna.kv.Main
```

Main runs the write benchmark and creates test.wal in the working directory (ignored by git). Delete it between runs if you want a fresh log.

## Benchmark

Main times 100,000 writes per run, 3 runs in a row, and prints operations per second. Each write appends to the WAL and inserts into the MemTable.

On my laptop the result was about 175,000 writes per second. The number depends heavily on the machine and on the durability setting below, so treat it as a rough figure.

Durability note: the WAL calls BufferedWriter.flush() after each write. That hands the data to the operating system's page cache but does not call fsync, so the log survives a process crash but not a power loss. Calling FileChannel.force() on every write would make writes durable and much slower; batching several writes per fsync (group commit) is the usual middle ground. Measuring all three settings is on the roadmap.

## Current limitations

This is a learning project, and these are the known gaps:

- Only one SSTable is searched. The get method reads sstable_001.txt, so data flushed to any other file is not found, and there is no compaction yet.
- The Bloom filter lives in memory only. It is rebuilt on each flush but not saved to disk, so after a restart it starts empty.
- Recovery is manual. recover() must be called explicitly, and the WAL is not truncated after a flush, so it replays entries that are already on disk.
- Entries are stored as plain key:value text lines, so keys or values that contain a colon or a newline are not supported. Deletes (tombstones) are not supported either.
- Lookups scan the SSTable line by line instead of using an index or binary search.
- There are no unit tests yet. JUnit is declared in pom.xml, but the tests are still to be written.

## Roadmap

- JUnit tests: put/get, get after flush, recovery after a simulated crash
- Benchmark three durability settings: no fsync, fsync per write, group commit
- Multiple SSTables, searched newest first, then compaction to merge them
- Persist the Bloom filter next to each SSTable
- Run recovery automatically on startup and truncate the WAL after a successful flush
- Deletes with tombstones
- Replace the TreeMap with a skip list
