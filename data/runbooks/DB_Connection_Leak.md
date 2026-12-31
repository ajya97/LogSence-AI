Error Type: DB_Connection_Leak

Severity: Critical (P1 on payment-gw and db-proxy, P2 on other services)

Primary Services: db-proxy, payment-gw, order-svc

Key Telemetry Signals: Large divergence between db_conn_pool and request_rate (e.g., high active DB connections even when request_rate is low or moderate), combined with rising error_rate on critical services (payment-gw, db-proxy) and 500 / 502 / 503 status codes.

Root Cause Summary

Application code or proxy layers are opening database connections without closing or returning them to the pool (missing finally / context manager blocks, long-running idle transactions, or deadlocked queries). As db_conn_pool approaches saturation (> 90 active connections), new requests fail with connection timeout errors.

Immediate Triage Steps

Check active vs. idle-in-transaction connections on the database:

SELECT state, count(*) FROM pg_stat_activity GROUP BY state;
SELECT pid, now() - query_start AS duration, state, query
FROM pg_stat_activity
WHERE state != 'idle'
ORDER BY duration DESC LIMIT 10;


Confirm whether db_conn_pool remains high while request_rate is flat or falling.

Prioritize payment-gw and db-proxy first, as leaks here block checkout and downstream services.

Simple Resolution Playbook

Terminate stuck idle-in-transaction sessions older than 5 minutes:

SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE state = 'idle in transaction'
  AND now() - state_change > interval '5 minutes';


Recycle the connection pooler (PgBouncer / db-proxy) or perform a rolling restart of the leaking service to release orphaned sockets.

Enforce pool guardrails: Set idle_in_transaction_session_timeout = '60s', pool_timeout = '10s', and cap max_pool_size per replica.

Long-term fix: Audit recent code changes for unclosed cursors/sessions and wrap DB calls in with / try-finally blocks.

Verification Criteria

db_conn_pool tracks proportionally with request_rate (stays < 65 under normal load).

error_rate drops below 0.05 and zero idle in transaction sessions exceed 1 minute.

