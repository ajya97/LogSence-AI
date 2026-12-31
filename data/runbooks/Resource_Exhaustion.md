Error Type: Resource_Exhaustion

Severity: High (P1 during peak hours 09:00–21:00, P2 off-peak)

Primary Services: auth-api, payment-gw, order-svc, search-engine, db-proxy

Key Telemetry Signals: Simultaneous spike or severe imbalance between cpu_usage and memory_usage, especially during peak hours (hour_of_day between 9 and 21), often accompanied by elevated latency_ms and HTTP 500 / 503 responses.

Root Cause Summary

The service container or host has hit a compute or memory ceiling due to traffic bursts, runaway threads, memory leaks, or unthrottled background workers. During peak hours (09:00–21:00), even a mismatch where CPU spikes while memory lags (or vice versa) indicates thread-pool starvation or GC thrashing.

Immediate Triage Steps

Check pod/container CPU and memory utilization and OOMKill history:

kubectl top pods -l app=<service>
kubectl describe pod <pod-name> | grep -i -E "OOMKilled|Limits|Requests"


Inspect top processes or thread dumps on the affected host to see whether CPU spin or heap growth is dominant.

Verify if hour_of_day falls in peak traffic (09:00–21:00) and check recent deployments from the last 2 hours.

Simple Resolution Playbook

Scale horizontally first to relieve immediate pressure:

kubectl scale deployment/<service> --replicas=+2


Restart degraded instances if memory_usage > 85% persists after scaling (clears leaked heap or stuck workers):

kubectl rollout restart deployment/<service>


Apply temporary rate limiting at the API gateway if request_rate exceeds normal capacity while pods warm up.

Long-term fix: Right-size container CPU/memory limits, enable Horizontal Pod Autoscaler (HPA) on CPU > 70%, and profile heap allocations.

Verification Criteria

cpu_usage stabilizes below 70% and memory_usage below 75% for 10 consecutive minutes.

status_code returns to 200 and latency_ms drops back toward baseline (< 150 ms).

