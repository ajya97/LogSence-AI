Error Type: Disk_IO_Bottleneck

Severity: High (P1 if affecting db-proxy or payment-gw, P2 otherwise)

Primary Services: db-proxy, order-svc, search-engine, payment-gw

Key Telemetry Signals: Elevated disk_io_wait interacting with erratic/high latency_ms, combined with rising error_rate and retry_count (retry storms amplifying disk queue depth).

Root Cause Summary

Storage throughput or IOPS is saturated due to heavy log writes, unindexed database scans, compaction/backup jobs, or full volumes. As disk_io_wait rises, requests time out and clients retry (retry_count spikes), creating a feedback loop that worsens I/O contention.

Immediate Triage Steps

Check disk utilization, I/O wait, and top I/O consumers on the host:

df -h
iostat -xz 1 3
iotop -o -b -n 3


Check for noisy background jobs (log rotation, snapshot backups, index rebuilds, or debug logging accidentally enabled).

Verify if retry_count is amplifying write load on the affected service.

Simple Resolution Playbook

Pause non-critical I/O jobs (analytics exports, backups, or heavy log verbosity) immediately.

Clear space if disk usage exceeds 85% (compress/rotate old logs or remove temporary files):

journalctl --vacuum-time=2d


Dampen retry storms: Temporarily cap client retry_count to <= 2 with exponential backoff + jitter so disk queues can drain.

Long-term fix: Upgrade volume IOPS tier, switch application logging to async/buffered writes, and schedule batch jobs outside peak hours.

Verification Criteria

disk_io_wait drops below 20%.

retry_count stabilizes at <= 3, error_rate returns below 0.05, and latency_ms normalizes.