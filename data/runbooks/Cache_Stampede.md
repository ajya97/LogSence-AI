Error Type: Cache_Stampede

Severity: High (P1 on search-engine and auth-api, P2 on others)

Primary Services: search-engine, auth-api, order-svc

Key Telemetry Signals: High request_rate paired with a sharp drop in cache_hit_ratio (cache misses under heavy traffic), causing surging latency_ms and HTTP 429 / 503 responses.

Root Cause Summary

A hot cache key expired simultaneously (or the cache cluster evicted/restarted), sending a flood of concurrent cache-miss requests straight to origin services and databases. Because request_rate is high while cache_hit_ratio drops, backend latency compounds rapidly.

Immediate Triage Steps

Check Redis / Memcached health, eviction rate, and hit ratio:

redis-cli info stats | grep -E "keyspace_hits|keyspace_misses|evicted_keys"
redis-cli info memory | grep -E "used_memory_human|maxmemory_human"


Identify hot keys causing misses:

redis-cli --hotkeys


Check if a recent deploy flushed the cache or changed cache key prefixes.

Simple Resolution Playbook

Enable stale-while-revalidate / fallback cache so requests serve slightly stale data while one background worker refreshes the key.

Pre-warm top hot keys and increase cache memory limit if evicted_keys is climbing.

Enable request coalescing (singleflight / mutex lock) on cache-miss paths so only one request recomputes an expired key while others wait briefly.

Add TTL jitter (base_ttl + random(0, 60s)) to prevent synchronized key expiration in the future.

Verification Criteria

cache_hit_ratio recovers above 0.75.

latency_ms returns below 150 ms and HTTP 429 / 503 rates fall to near zero.

