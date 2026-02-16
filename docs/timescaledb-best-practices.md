# TimescaleDB Best Practices for Air Quality IoT Sensors

## Schema Design

**Core Table Structure:**
```sql
CREATE TABLE air_quality_metrics (
  time        TIMESTAMPTZ NOT NULL,
  sensor_id   BIGINT NOT NULL,
  pm25        FLOAT8,
  pm10        FLOAT8,
  co2         FLOAT8,
  co          FLOAT8,
  no2         FLOAT8,
  o3          FLOAT8,
  so2         FLOAT8,
  ch4         FLOAT8,
  c3h8        FLOAT8,
  h2s         FLOAT8,
  nh3         FLOAT8,
  h2          FLOAT8,
  temperature FLOAT8,
  humidity    FLOAT8,
  pressure    FLOAT8
);

SELECT create_hypertable('air_quality_metrics', 'time',
  if_not_exists => TRUE);
```

**Design rationale:** Narrow schema with one row per measurement interval. Numeric columns use FLOAT8 for sensor precision. Allow NULLs for sensors not reporting all metrics.

## Partitioning & Indexing Strategy

**Hypertable configuration:**
- **Time partition:** 1 day (86,400 seconds) for balanced chunk management
- **Space partition:** `sensor_id` for 100-1000 sensors to improve parallel query execution

```sql
SELECT add_dimension('air_quality_metrics', 'sensor_id',
  number_partitions => 16);
```

**Composite indexes (critical for performance):**
```sql
-- Primary query pattern: filter by sensor + time range
CREATE INDEX idx_sensor_time ON air_quality_metrics
  (sensor_id DESC, time DESC);

-- Real-time dashboard (last 24h per sensor)
CREATE INDEX idx_time_sensor ON air_quality_metrics
  (time DESC, sensor_id);
```

**Why this works:** Most queries filter by sensor_id with time range. Descending order on time accelerates "recent data first" dashboard queries. Avoids indexing numeric columns (PM2.5, etc.) which would bloat indexes without significant benefit.

## Continuous Aggregates for Downsampling

**Hourly rollup (from 1-10min raw data):**
```sql
CREATE MATERIALIZED VIEW air_quality_1h WITH (timescaledb.continuous) AS
SELECT time_bucket('1 hour', time) AS hour,
       sensor_id,
       AVG(pm25)        AS pm25_avg,
       MAX(pm25)        AS pm25_max,
       MIN(pm25)        AS pm25_min,
       AVG(temperature) AS temp_avg,
       AVG(humidity)    AS humidity_avg,
       COUNT(*)         AS sample_count
FROM air_quality_metrics
GROUP BY hour, sensor_id
WITH DATA;

-- Automatic refresh policy
SELECT add_continuous_aggregate_policy('air_quality_1h',
  start_offset => INTERVAL '2 hours',
  end_offset => INTERVAL '1 hour',
  schedule_interval => INTERVAL '30 minutes');
```

**Daily rollup (optional, for 1-year retention):**
```sql
CREATE MATERIALIZED VIEW air_quality_1d WITH (timescaledb.continuous) AS
SELECT time_bucket('1 day', hour) AS day,
       sensor_id,
       AVG(pm25_avg) AS pm25_avg,
       MAX(pm25_max) AS pm25_max,
       COUNT(*)      AS observation_count
FROM air_quality_1h
GROUP BY day, sensor_id;
```

**Real-time aggregation:** Set `timescaledb.materialized_only = false` in queries to blend fresh raw data with materialized aggregates, avoiding stale dashboard reads.

## Data Retention & Automated Cleanup

**1-year retention policy on raw data:**
```sql
SELECT add_retention_policy('air_quality_metrics',
  INTERVAL '1 year',
  if_not_exists => TRUE);
```

**Compression schedule (chunks older than 7 days):**
```sql
ALTER TABLE air_quality_metrics SET (
  timescaledb.compress,
  timescaledb.compress_segmentby = 'sensor_id',
  timescaledb.compress_orderby = 'time DESC'
);

SELECT add_compression_policy('air_quality_metrics',
  INTERVAL '7 days',
  if_not_exists => TRUE);
```

**Why:** Raw metrics drop after 1yr auto-purge. Keep hourly aggregates indefinitely (minimal storage after compression). Daily rollups enable 5+ year historical analysis without storage bloat. Compression reduces chunk size by 90%+.

## Common Query Patterns

**Last 24h dashboard (millisecond response):**
```sql
SELECT time_bucket('1 minute', time) AS minute,
       sensor_id,
       AVG(pm25) AS pm25_avg,
       AVG(temperature) AS temp_avg
FROM air_quality_metrics
WHERE sensor_id = $1 AND time > NOW() - INTERVAL '24 hours'
GROUP BY minute, sensor_id
ORDER BY minute DESC;
```

**30-day trend analysis:**
```sql
SELECT day, sensor_id, pm25_avg, sample_count
FROM air_quality_1d
WHERE sensor_id = $1 AND day > NOW() - INTERVAL '30 days'
ORDER BY day DESC;
```

**Multi-sensor comparison (realtime):**
```sql
SELECT sensor_id,
       AVG(pm25) as pm25_avg,
       MAX(pm25) as pm25_max
FROM air_quality_metrics
WHERE time > NOW() - INTERVAL '1 hour'
GROUP BY sensor_id
ORDER BY pm25_avg DESC;
```

## Performance Optimization Tips

1. **Batch inserts:** Use multi-row INSERT with 1000+ rows to maximize throughput
2. **Variable sampling rates:** Handle 1sec (indoor) vs 10min (outdoor) via continuous aggregates; don't create separate tables
3. **Chunk management:** Monitor `_timescaledb_catalog.chunk` for sizing; tune `chunk_time_interval` if chunks exceed 1GB
4. **Query hints:** Use `SET work_mem = '256MB'` for large aggregations over 30+ days
5. **Late arriving data:** TimescaleDB handles out-of-order inserts; no schema changes needed
6. **Metrics pruning:** Nullable numeric columns allow sparse sensor configurations (not all sensors measure all 14 metrics)

## Storage Projections

**Assumptions:** 10 sensors → 100 sensors scale, 15 metrics per row, ~50KB raw chunk.

| Scenario | Raw (1yr) | 1h Agg (1yr) | Total |
|----------|-----------|-------------|-------|
| 10 sensors, 10min sampling | ~350MB | ~15MB | 365MB |
| 100 sensors, 10min sampling | ~3.5GB | ~150MB | 3.65GB |
| 100 sensors, 1sec sampling | ~35GB | ~1.5GB | 36.5GB |

Compression reduces raw by 90%; retention policy auto-purges after 1yr.

## Unresolved Questions

- **Sensor drift calibration:** Store calibration metadata separately? (outside scope of time-series table)
- **Multi-location scaling:** Should location_id be added to space partitioning for 1000+ sensors across regions?
- **Real-time alerting:** Use separate streaming table + materialized views or materialized view change data capture?

---

**References:**
- [TimescaleDB Hypertables Best Practices](https://www.tigerdata.com/learn/best-practices-time-series-data-modeling-single-or-multiple-partitioned-tables-aka-hypertables)
- [Continuous Aggregates Documentation](https://www.tigerdata.com/docs/use-timescale/latest/continuous-aggregates/)
- [Data Retention Policies](https://docs.timescale.com/use-timescale/latest/data-retention/create-a-retention-policy/)
- [Composite Index Optimization](https://blog.timescale.com/blog/use-composite-indexes-to-speed-up-time-series-queries-sql-8ca2df6b3aaa/)
- [Columnar Compression](https://docs.timescale.com/use-timescale/latest/compression/)
- [IoT Data Simulation](https://docs.timescale.com/tutorials/latest/simulate-iot-sensor-data/)
- [GitHub TimescaleDB Examples](https://github.com/timescale/examples)
