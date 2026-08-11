# LSM-Tree Database Index

An educational Python implementation of a database index based on the **Log-Structured Merge Tree (LSM-tree)** architecture. The project combines B+ trees, leveled compaction, tombstone-based deletion, a fact table, and a small query engine for comparing indexed lookups with full table scans.

## Features

- B+ tree used as the mutable in-memory table (memtable)
- Automatic memtable flush after 1,000 entries
- Three LSM levels with capacities of 1,000, 3,000, and 9,000 entries
- Segment merging and leveled compaction
- Tombstones for logically deleted records
- Secondary indexes on selected dimension columns
- Equality predicates combined with `AND` and `OR`
- Indexed execution and full-scan execution
- Aggregate operations: `COUNT`, `SUM`, `AVG`, `MIN`, and `MAX`
- CSV/schema loading helpers and a separate interactive SQL-like interface

## How it works

New index entries are first written to a B+ tree memtable. When the configured capacity is reached, the memtable is copied into an immutable segment at level 0. If a level exceeds its capacity, its segments are merged, deleted IDs are filtered out, and the result is promoted to the next level.

For an equality lookup, the index searches the current memtable and all existing segments, combines the matching row IDs, and removes IDs marked by tombstones. The query engine then retrieves the corresponding records from the fact table and optionally calculates an aggregate.

```text
Insert / Delete
       |
       v
B+ tree memtable --flush--> Level 0 --compact--> Level 1 --compact--> Level 2
       |                         |                   |                   |
       +-------------------------+-------------------+-------------------+
                                 |
                          equality lookup
                                 |
                                 v
                         matching row IDs
                                 |
                          Fact table / aggregate
```

## Project structure

```text
baze2/
|-- main.py                 # Complete standalone implementation and demo
|-- lsm_index/
|   |-- main.py             # Interactive SQL-like application
|   |-- bplustree.py        # B+ tree implementation
|   |-- lsm_index.py        # LSM levels, flushing, compaction, tombstones
|   |-- fact_table.py       # Fact-table abstraction
|   |-- query_engine.py     # Filtering and aggregate execution
|   |-- sql_parser.py       # Parser for SELECT, INSERT, and DELETE
|   |-- utils.py            # CSV generation and loading
|   |-- fact_table.csv      # Generated sample dataset
|   `-- queries.txt         # Example query specification
`-- README.md
```

## Requirements

- Python 3.8 or newer
- No third-party packages are required

## Running the standalone demo

From the project root, run:

```bash
python main.py
```

The demo:

1. creates 3,199 synthetic fact-table rows;
2. builds indexes for `D1` and `D3`;
3. triggers memtable flushing and level compaction;
4. executes indexed `AND` queries and aggregate operations;
5. deletes several rows using tombstones; and
6. executes an `OR` query using a full table scan.

Example output includes the number of segments and entries at every LSM level, the number of matching rows, aggregate results, and the state of the indexes after deletion.

## Running the interactive version

Open the modular implementation directory and run its entry point:

```bash
cd lsm_index
python main.py
```

At startup, the application generates a sample fact table containing 6,000 rows and asks which columns should be indexed:

```text
Unesi kolone za indeks, npr. D1,D2,D3: D1,D2,D3
```

You can then enter SQL-like statements. End the session with `exit` or `quit`.

```sql
SELECT ID,D1,Fact1 FROM fact_table WHERE D1 = 'A';

SELECT SUM(Fact1) FROM fact_table WHERE D2 = 'D';

INSERT INTO fact_table (ID,D1,D2,D3,Fact1,Fact2)
VALUES (6001,'A','D','U6001',75,450);

DELETE FROM fact_table WHERE ID = 6001;
```

## Using the query engine in Python

The standalone implementation can also be imported and used programmatically:

```python
from main import FactTable, LSMIndex, QueryEngine

columns = ["ID", "D1", "D2", "D3", "Fact1", "Fact2"]
table = FactTable(columns)
indexes = {
    "D1": LSMIndex("D1"),
    "D3": LSMIndex("D3"),
}
engine = QueryEngine(table, indexes)

row = {
    "ID": 1,
    "D1": "A1",
    "D2": "X1",
    "D3": "B1",
    "Fact1": 25.0,
    "Fact2": 8,
}

table.insert(row)
for column, index in indexes.items():
    index.insert(row["ID"], row[column])

count = engine.execute(
    predicates=[("D1", "A1"), ("D3", "B1")],
    logic_ops=["AND"],
    agg="count",
    use_index=True,
)

print(count)
```

## Current limitations

This is a learning-oriented implementation rather than a production storage engine:

- Only equality predicates are supported.
- LSM segments are represented by in-memory B+ trees; they are not persisted as SSTable files.
- There is no write-ahead log, transaction handling, or crash recovery.
- B+ tree deletion does not aggressively rebalance nodes.
- The modular SQL-like interface is intentionally small. Its current filtering path treats multiple predicates as `AND`, so the standalone query engine should be used when testing `OR` behavior or explicit index-versus-scan execution.

## Author

**Mateja Plazinić**  
[GitHub profile](https://github.com/matejaplazinic)
