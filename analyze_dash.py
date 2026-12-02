import os
import glob
import pandas as pd
import matplotlib.pyplot as plt

RESULTS_DIR = "results"
GRAPHS_DIR = "graphs"
os.makedirs(GRAPHS_DIR, exist_ok=True)

AVG_LINK_BW = {
    "stable": 2000.0,
    "stepdown": 1800.0,
    "oscillating": 2300.0,
}

STRATEGY_LABELS = {
    "abrDynamic": "Dynamic ABR",
    "abrBola": "BOLA (Buffer)",
    "abrThroughput": "Throughput",
}

files = sorted(glob.glob(os.path.join(RESULTS_DIR, "*.csv")))
if not files:
    print(f"[ERROR] '{RESULTS_DIR}/' folder mein koi CSV file nahi mili.")
    exit(1)

summary_rows = []
data_by_profile = {}

for f in files:
    fname = os.path.basename(f).replace(".csv", "")
    parts = fname.split("_", 1)
    if len(parts) != 2:
        print(f"[SKIP] Filename format galat hai: {fname}.csv")
        continue

    profile, strategy = parts[0].lower(), parts[1]
    df = pd.read_csv(f)
    if df.empty:
        continue

    df["time_sec"] = pd.to_numeric(df["time_sec"], errors="coerce")
    df["bitrate_kbps"] = pd.to_numeric(df["bitrate_kbps"], errors="coerce")
    df["buffer_sec"] = pd.to_numeric(df["buffer_sec"], errors="coerce")

    avg_bitrate = df["bitrate_kbps"].mean()
    avg_buffer = df["buffer_sec"].mean()
    total_stalls = int(df["stalls"].max())
    total_switches = int(df["switches"].max())
    duration_sec = max(len(df), 1)

    rebuffer_samples = (df["buffer_sec"] <= 0.2).sum()
    rebuffer_ratio = (rebuffer_samples / duration_sec) * 100.0

    avg_switch_mag_mbps = df["bitrate_kbps"].diff().abs().mean() / 1000.0
    if pd.isna(avg_switch_mag_mbps):
        avg_switch_mag_mbps = 0.0

    expected_bw = AVG_LINK_BW.get(profile, 2000.0)
    bw_utilization = min((avg_bitrate / expected_bw) * 100.0, 100.0)

    qoe = (avg_bitrate / 1000.0) - (1.5 * total_stalls) - (1.0 * avg_switch_mag_mbps)

    summary_rows.append({
        "Profile": profile.capitalize(),
        "Strategy": STRATEGY_LABELS.get(strategy, strategy),
        "Avg_Bitrate_kbps": round(avg_bitrate, 1),
        "Avg_Buffer_sec": round(avg_buffer, 2),
        "Stall_Count": total_stalls,
        "Rebuffer_Ratio_%": round(rebuffer_ratio, 2),
        "Bitrate_Switches": total_switches,
        "BW_Utilization_%": round(bw_utilization, 1),
        "Composite_QoE": round(qoe, 3),
    })

    data_by_profile.setdefault(profile, {})[strategy] = df

# 1. Summary Table Save Karo
summary_df = pd.DataFrame(summary_rows)
summary_csv = os.path.join(GRAPHS_DIR, "qoe_summary.csv")
summary_df.to_csv(summary_csv, index=False)
print("\n=== EXPERIMENTAL SUMMARY ===")
print(summary_df.to_string(index=False))
print(f"\nSaved summary table to: {summary_csv}")

# 2. Time-Series Graphs (Bitrate & Buffer)
for profile, strat_dict in data_by_profile.items():
    fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True)

    for strat, df in strat_dict.items():
        label = STRATEGY_LABELS.get(strat, strat)
        axes[0].plot(df["time_sec"], df["bitrate_kbps"], label=label, linewidth=2)
        axes[1].plot(df["time_sec"], df["buffer_sec"], label=label, linewidth=2)

    axes[0].set_title(f"{profile.capitalize()} Bandwidth Profile — Bitrate & Buffer Over Time")
    axes[0].set_ylabel("Bitrate (kbps)")
    axes[0].grid(True, linestyle="--", alpha=0.5)
    axes[0].legend()

    axes[1].set_xlabel("Playback Time (seconds)")
    axes[1].set_ylabel("Buffer Level (seconds)")
    axes[1].grid(True, linestyle="--", alpha=0.5)
    axes[1].legend()

    out_path = os.path.join(GRAPHS_DIR, f"{profile}_timeseries.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()
    print(f"Saved graph: {out_path}")

# 3. Comparison Bar Charts
if not summary_df.empty:
    metrics = [
        ("Avg_Bitrate_kbps", "Average Bitrate (kbps)", "comparison_bitrate.png"),
        ("Bitrate_Switches", "Total Bitrate Switches", "comparison_switches.png"),
        ("Composite_QoE", "Composite QoE Score (Higher is Better)", "comparison_qoe.png"),
    ]
    for col, ylabel, filename in metrics:
        pivot = summary_df.pivot(index="Profile", columns="Strategy", values=col)
        ax = pivot.plot(kind="bar", figsize=(9, 5), rot=0)
        ax.set_title(f"ABR Strategy Comparison — {ylabel}")
        ax.set_ylabel(ylabel)
        ax.grid(axis="y", linestyle="--", alpha=0.5)
        plt.tight_layout()
        out_path = os.path.join(GRAPHS_DIR, filename)
        plt.savefig(out_path, dpi=200)
        plt.close()
        print(f"Saved graph: {out_path}")
