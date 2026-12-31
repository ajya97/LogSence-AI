"""
Synthetic Server Logs Data Generator (Multi-Class Error Types)
--------------------------------------------------------------
Generates a realistic server-log Pandas DataFrame (`df`) with a 5-class
`error_type` target variable and hard non-linear feature interactions
calibrated so that non-linear ML models (GradientBoosting, HistGradientBoosting,
RandomForest, XGBoost, MLP) land in the 85%–90% accuracy band while linear
baselines stay around ~40%.
"""

import numpy as np
import pandas as pd

ERROR_CLASSES = np.array(
    [
        "Normal",
        "Resource_Exhaustion",
        "DB_Connection_Leak",
        "Cache_Stampede",
        "Disk_IO_Bottleneck",
    ]
)


def generate_synthetic_logs(
    n_samples: int = 15000,
    noise_std: float = 0.06,
    normal_baseline: float = 0.48,
    random_state: int = 42,
) -> pd.DataFrame:
    """
    Generate a synthetic server logs DataFrame with hard non-linear feature
    interactions and multi-class `error_type` labels calibrated for 85%–90%
    model accuracy.

    Parameters
    ----------
    n_samples : int, default=15000
        Number of log rows to generate.
    noise_std : float, default=0.06
        Gaussian noise applied to class logits. Increase slightly (e.g. 0.08)
        to lower accuracy, or decrease (e.g. 0.04) to raise accuracy.
    normal_baseline : float, default=0.48
        Baseline logit for the `Normal` class (controls ~38-40% Normal share).
    random_state : int, default=42
        Random seed for reproducibility.

    Returns
    -------
    pd.DataFrame
        DataFrame with server log telemetry, contextual fields, and
        multi-class target column `error_type`.
    """
    rng = np.random.default_rng(random_state)

    # 1. Contextual & temporal log attributes
    timestamps = pd.date_range("2026-01-01", periods=n_samples, freq="30s")
    hour_of_day = timestamps.hour.to_numpy()
    services = np.array(
        ["auth-api", "payment-gw", "order-svc", "search-engine", "db-proxy"]
    )
    service_idx = rng.integers(0, len(services), size=n_samples)
    service_col = services[service_idx]

    # 2. Correlated latent telemetry factors
    load_factor = rng.normal(0.0, 1.0, size=n_samples)
    cpu_z = 0.60 * load_factor + rng.normal(0.0, 0.80, size=n_samples)
    mem_z = 0.55 * load_factor + rng.normal(0.0, 0.83, size=n_samples)
    latency_z = 0.45 * load_factor + rng.normal(0.0, 0.89, size=n_samples)
    req_z = 0.55 * load_factor + rng.normal(0.0, 0.83, size=n_samples)
    db_z = 0.35 * req_z + rng.normal(0.0, 0.93, size=n_samples)
    cache_z = rng.normal(0.0, 1.0, size=n_samples)
    disk_z = rng.normal(0.0, 1.0, size=n_samples)
    err_z = rng.normal(0.0, 1.0, size=n_samples)
    retry_z = 0.30 * err_z + rng.normal(0.0, 0.95, size=n_samples)

    # Map latent factors into realistic server log ranges
    cpu_usage = np.clip(52.0 + 18.0 * cpu_z, 2.0, 99.9)
    memory_usage = np.clip(58.0 + 16.0 * mem_z, 5.0, 99.5)
    latency_ms = np.clip(np.exp(4.8 + 0.55 * latency_z), 12.0, 6000.0)
    request_rate = np.clip(220.0 + 95.0 * req_z, 5.0, 1200.0)
    db_conn_pool = np.clip(np.round(45.0 + 18.0 * db_z), 1, 150).astype(int)
    cache_hit_ratio = np.clip(0.75 + 0.14 * cache_z, 0.05, 0.99)
    disk_io_wait = np.clip(18.0 + 10.0 * disk_z, 0.5, 95.0)
    error_rate = np.clip(0.04 + 0.03 * np.exp(0.6 * err_z), 0.0, 0.60)
    retry_count = np.clip(np.round(3.5 + 2.2 * retry_z), 0, 15).astype(int)

    # 3. Hard non-linear class logits (no single feature leaks error_type)
    is_peak = np.where((hour_of_day >= 9) & (hour_of_day <= 21), 1.0, -1.0)
    is_critical_svc = np.where(np.isin(service_idx, [1, 4]), 1.0, -1.0)

    # Class 1: Resource_Exhaustion (XOR-like CPU * Memory + peak-hour imbalance)
    score_resource = 1.40 * (cpu_z * mem_z) + 0.55 * is_peak * (cpu_z - mem_z)

    # Class 2: DB_Connection_Leak (quadratic DB vs traffic divergence + critical svc)
    score_db_leak = (
        0.95 * ((db_z - req_z) ** 2 - 1.0)
        + 0.60 * is_critical_svc * (db_z * err_z)
    )

    # Class 3: Cache_Stampede (heavy traffic * cache miss + latency amplification)
    score_cache = -1.45 * (req_z * cache_z) + 0.65 * (latency_z * (-cache_z))

    # Class 4: Disk_IO_Bottleneck (sinusoidal latency * disk I/O + error * retry)
    score_disk = 1.35 * np.sin(1.25 * latency_z) * disk_z + 0.85 * (err_z * retry_z)

    # Standardize error logits so all 4 error classes compete cleanly
    err_scores = np.column_stack(
        [score_resource, score_db_leak, score_cache, score_disk]
    )
    err_scores = (err_scores - err_scores.mean(axis=0)) / err_scores.std(axis=0)

    # Class 0: Normal baseline competing against the 4 error classes
    normal_col = np.full((n_samples, 1), normal_baseline)
    class_logits = np.hstack([normal_col, err_scores])

    # Add calibrated irreducible noise before argmax
    noisy_logits = class_logits + rng.normal(0.0, noise_std, size=class_logits.shape)
    class_idx = np.argmax(noisy_logits, axis=1)
    error_type = ERROR_CLASSES[class_idx]

    # 4. Realistic HTTP status_code with overlap (non-leaking)
    status_code = np.where(
        (error_rate > 0.14) & (rng.random(n_samples) < 0.65),
        rng.choice([500, 502, 503], size=n_samples),
        np.where(
            (request_rate > 340) & (rng.random(n_samples) < 0.35),
            429,
            np.where(rng.random(n_samples) < 0.08, 400, 200),
        ),
    )

    df = pd.DataFrame(
        {
            "timestamp": timestamps,
            "hour_of_day": hour_of_day,
            "service": service_col,
            "cpu_usage": np.round(cpu_usage, 2),
            "memory_usage": np.round(memory_usage, 2),
            "latency_ms": np.round(latency_ms, 2),
            "request_rate": np.round(request_rate, 2),
            "db_conn_pool": db_conn_pool,
            "cache_hit_ratio": np.round(cache_hit_ratio, 4),
            "disk_io_wait": np.round(disk_io_wait, 2),
            "error_rate": np.round(error_rate, 4),
            "retry_count": retry_count,
            "status_code": status_code,
            "error_type": error_type,
        }
    )

    return df

df = generate_synthetic_logs(n_samples=20000)
df.to_csv("logs/training_logs.csv",index=False)
df = generate_synthetic_logs(n_samples=2000)
df.to_csv("logs/live_logs.csv",index=False)