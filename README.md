# Master Thesis — Wikipedia Event Streaming and Druid Analytics

This repository contains experiments and tooling for a streaming analytics pipeline: **Wikimedia live events → Apache Kafka → Apache Druid**, with SQL workloads that compare **exact distinct counts** to **Theta sketch** and **HyperLogLog** approximations, plus optional **resource metrics** visualization.

---

## What this project does

1. **Collect events** — Scripts connect to Wikimedia’s EventStreams (Server-Sent Events) and write normalized edit events to CSV (`wikipedia_events_kafka_producer.py`).
2. **Stream to Kafka** — CSV rows are published to the `wikipedia-events` topic (`stream_csv_to_kafka.py`).
3. **Query in Druid** — SQL in `extract_data/queries_final.sql` and `extract_data/new_queries_final.sql` targets raw and sketch-based datasources (e.g. `wikipedia-events`, `wikipedia-events-theta-sketch`, `wikipedia-events-hll-sketch`).
4. **Measure throughput** — `throughput.py` fires concurrent Druid SQL requests against the broker to estimate queries per second under load.
5. **Observe runtime metrics** — `druid-metrics-receiver` is a small **Express + Socket.IO** service that accepts POSTed Druid metrics and pushes them to a browser dashboard (`public/index.html`).

---

## Repository layout

| Path | Purpose |
|------|---------|
| `extract_data/` | Primary scripts: EventStreams producer, Kafka CSV publisher, throughput test, sample SQL. Includes `events.csv` / `events_dummy.csv` samples. |
| `CSV_data/` | Duplicate/variant copies of the same style of scripts and data (including a notes file named like a Dockerfile). |
| `druid-metrics-receiver/` | Node.js metrics relay and static dashboard (`server.js`, `public/`). |
| `start_services.sh` / `stop_services.sh` | Start/stop ZooKeeper, a **3-broker** Kafka cluster, Druid micro-quickstart, and a Docker metrics dashboard. |
| `kafka_2.13-3.7.0/` | Bundled Kafka binaries and broker configs (`server_0.properties` … `server_2.properties`). |
| `gradle-8.7/` | Bundled Gradle distribution (no Gradle project at repo root). |
| `kafka-wikipedia-data-stream/` | Placeholder directory (empty). |

---

## Prerequisites

- **Java** — For ZooKeeper and Kafka.
- **Python 3** — For ingestion and benchmarks (`kafka-python`, `requests`, `sseclient`, etc.; install as needed for each script).
- **Node.js** — For `druid-metrics-receiver` (`npm install` in that folder).
- **Docker** — `start_services.sh` runs `metrics-dashboard:latest` on port **3000** (you must build or supply that image, or run the Node app instead; see below).
- **Apache Druid** — The startup script invokes `apache-druid-29.0.0/bin/start-micro-quickstart` from the **parent directory of this repo** (not vendored here). Install and unpack Druid so that path exists, or edit `start_services.sh` to match your install.

---

## Starting and stopping the stack

From the repository root:

```bash
./start_services.sh
./stop_services.sh
```

**`start_services.sh` roughly:**

1. Runs Docker: `metrics-dashboard:latest` on port **3000** (waits until the port is open).
2. Starts ZooKeeper from `kafka_2.13-3.7.0/` (expects ZooKeeper on **2182** per `waitForPort`).
3. Starts three Kafka brokers on **9092**, **9093**, **9094** (`server_0.properties` … `server_2.properties`).
4. Starts Druid micro-quickstart (broker UI often on **8888**; script waits for that port).

**`stop_services.sh`** kills Druid, Kafka, and ZooKeeper processes by name and stops all running Docker containers.

Adjust ports or paths in the scripts if your environment differs.

---

## Python workflows (typical)

**1. Capture live events to CSV** (from `extract_data/`):

```bash
python wikipedia_events_kafka_producer.py --output_file events.csv --events_to_produce 1000
```

**2. Publish a CSV to Kafka** (broker `localhost:9092`, topic `wikipedia-events` by default in `stream_csv_to_kafka.py`):

```bash
python stream_csv_to_kafka.py --csv_file events.csv --num_rows 500
```

**3. Druid SQL throughput test** (broker SQL at `http://localhost:8082/druid/v2/sql` in `throughput.py`):

```bash
python throughput.py --duration 60 --num_users 4
```

**4. Datasource size on disk** (`CSV_data/data_size.py` — Coordinator API):

```bash
python data_size.py --datasource_name <name> --host localhost --port 8081
```

---

## Druid metrics dashboard (Node)

In `druid-metrics-receiver/`:

```bash
npm install
npm start   # nodemon server.js; listens on port 3000
```

The server exposes `POST /metrics` (JSON array of Druid metric objects), filters to metrics such as `query/cpu/time`, `sys/cpu`, `sys/mem/used`, and `sys/mem/max`, and broadcasts updates over Socket.IO to `public/index.html`.

**Note:** If you use `start_services.sh` as written, it already binds port **3000** to Docker. Either use the Docker image that mirrors this app, change the Docker port in the script, or run the Node server on another port and update the dashboard URL accordingly.

---

## Default network ports (reference)

| Service | Port(s) |
|---------|---------|
| Metrics dashboard (Docker or Node) | 3000 |
| ZooKeeper | 2182 (per this repo’s Kafka config) |
| Kafka brokers | 9092, 9093, 9094 |
| Druid router (micro-quickstart) | 8888 (typical; confirm in your Druid config) |
| Druid broker SQL | 8082 (used by `throughput.py`) |
| Druid Coordinator | 8081 (used by `data_size.py`) |

---

## SQL and datasources

Analytic queries and variants for **raw**, **Theta sketch**, and **HLL** datasources are collected in:

- `extract_data/queries_final.sql`
- `extract_data/new_queries_final.sql`
- `CSV_data/# Query 1: Counting Unique Users.dockerfile` (SQL notes, despite the filename)

You must define matching **ingestion specs / datasources** in your Druid cluster so these table names and sketch columns exist.

---

## Large and generated files

The repo may contain large CSVs (`events.csv` ~20MB) and Kafka log files under `kafka_2.13-3.7.0/logs/`. Consider adding them to `.gitignore` in new clones if you do not want to track logs and data.

---

## License and third-party software

This project bundles or assumes **Apache Kafka**, **Apache Druid**, and **Gradle** distributions under their respective Apache licenses. Wikimedia EventStreams data is subject to Wikimedia’s terms of use.
