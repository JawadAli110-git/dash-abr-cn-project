# Technical Report: Adaptive Bitrate Video Streaming with DASH — Throughput-Based vs Buffer-Based ABR

**Course:** CS3001 Computer Networks (Fall 2026)  
**Authors:** Jawad Ali (`24K-0907`), Adeel Rehman (`24K-0910`)  
**Testbed Environment:** Ubuntu on WSL2 (`172.24.151.242`) & Windows Host (`172.24.144.1`)

---

## 1. Executive Summary
This report presents the implementation and experimental evaluation of a locally hosted MPEG-DASH adaptive video streaming system built with FFmpeg, Nginx, Linux Traffic Control (`tc`), and `dash.js`. Three Adaptive Bitrate (ABR) strategies—**Throughput-Based (`abrThroughput`)**, **BOLA / Buffer-Based (`abrBola`)**, and **Dynamic ABR (`abrDynamic`)**—were evaluated across three controlled network conditions (**Stable**, **Step-Down**, and **Oscillating**), conducting **3 runs per condition (9 runs total)**.

Our measurements show a clear performance trade-off:
- Under **Stable (2 Mbps)** bandwidth, **Dynamic ABR** delivered the highest Composite QoE (`1.438`), achieving `1443.2 kbps` average bitrate (`72.2%` link utilization) with `0` stalls and only `1` bitrate switch.
- Under harsh network transitions (**Step-Down** and **Oscillating**), **BOLA (Buffer-Based)** achieved the highest Composite QoE (`-2.304` and `-2.462`, respectively) by keeping rebuffering stalls lower than Dynamic ABR and Throughput-Based ABR.

---

## 2. System Design & Testbed Setup
- **Multi-Bitrate Encoding & DASH Packaging (F1–F2):** Source video (`input.mp4`) was transcoded using FFmpeg (`libx264`, AAC `128 kbps`) into five representations (`300 kbps`, `700 kbps`, `1500 kbps`, `2500 kbps`, `4000 kbps`) segmented into 4-second `.m4s` chunks indexed by `manifest.mpd`.
- **HTTP Streaming Server (F3):** Nginx (`1.28.3`) serves DASH segments over HTTP/TCP port `80` with `Cache-Control: no-cache`, CORS headers, and DASH MIME types.
- **Controlled Bandwidth Profiles (F4):** Linux `tc` Token Bucket Filter (`tbf`, `burst 32kbit`, `latency 400ms`) was applied to WSL2 `eth0` egress:
  1. **Stable:** Constant `2 Mbps`.
  2. **Step-Down:** `4 Mbps` for 45 seconds, then sharp drop to `600 kbps`.
  3. **Oscillating:** Alternating `4 Mbps` (20s) and `600 kbps` (20s) across 5 cycles.
- **Adaptive Client & Automated Analysis (F5–F8):** Browser-based `dash.js` v4.7.4 player (with DevTools cache disabled) logged per-second bitrate, buffer level, stalls, and quality switches to CSV, processed via `analyze_dash.py`.

---

## 3. Evaluation Metrics & Composite QoE Model
Composite Quality of Experience (QoE) balances video quality against playback stalls and quality instability:

$$\text{QoE} = \overline{R}_{\text{Mbps}} - 1.5 \times N_{\text{stalls}} - 1.0 \times \overline{|\Delta R|}_{\text{Mbps}}$$

where $\overline{R}_{\text{Mbps}}$ is the mean playback bitrate in Mbps, $N_{\text{stalls}}$ is the total stall count, and $\overline{|\Delta R|}_{\text{Mbps}}$ is the average bitrate switch magnitude in Mbps.

---

## 4. Experimental Results (3 Network Conditions x 3 Runs per Condition)

| Network Profile | ABR Strategy | Avg Bitrate (kbps) | Avg Buffer (s) | Stalls | Rebuffer Ratio (%) | Bitrate Switches | BW Utilization (%) | Composite QoE |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Stable (2 Mbps)** | Dynamic ABR | **1443.2** | 9.34 | **0** | 0.00 | **1** | **72.2** | **1.438** |
| **Stable (2 Mbps)** | BOLA (Buffer) | 416.0 | 12.56 | **0** | 0.00 | 5 | 20.8 | 0.394 |
| **Stable (2 Mbps)** | Throughput | 474.4 | 12.19 | 1 | 1.16 | 6 | 23.7 | -1.051 |
| **Step-Down (4M to 600k)** | BOLA (Buffer) | 707.7 | 11.25 | **2** | 0.55 | **3** | 39.3 | **-2.304** |
| **Step-Down (4M to 600k)** | Throughput | 658.6 | 13.05 | **2** | 0.00 | **3** | 36.6 | -2.362 |
| **Step-Down (4M to 600k)** | Dynamic ABR | **725.9** | 9.54 | 4 | 0.59 | 4 | **40.3** | -5.298 |
| **Oscillating (4M / 600k)** | BOLA (Buffer) | 573.4 | 11.99 | **2** | 0.59 | 7 | 24.9 | **-2.462** |
| **Oscillating (4M / 600k)** | Throughput | **638.3** | 27.20 | 3 | 1.14 | **5** | **27.8** | -3.888 |
| **Oscillating (4M / 600k)** | Dynamic ABR | 612.6 | 41.46 | 3 | 0.00 | 6 | 26.6 | -3.923 |

### Performance Visualizations

#### Time-Series Adaptation (Bitrate & Buffer Level)
![Stable Bandwidth Time Series](graphs/stable_timeseries.png)
![Step-Down Bandwidth Time Series](graphs/stepdown_timeseries.png)
![Oscillating Bandwidth Time Series](graphs/oscillating_timeseries.png)

#### Cross-Strategy Metric Comparisons
![Average Bitrate Comparison](graphs/comparison_bitrate.png)
![Bitrate Switches Comparison](graphs/comparison_switches.png)
![Composite QoE Comparison](graphs/comparison_qoe.png)

---

## 5. Quantitative Analysis & Discussion

### 5.1 Stable Bandwidth (2 Mbps)
- **Dynamic ABR** outperformed both alternatives by locking onto the `1500 kbps` tier quickly (`1443.2 kbps` average, `72.2%` bandwidth utilization) with zero stalls and only `1` switch (`QoE = 1.438`).
- **BOLA** maintained zero stalls and a healthy `12.56 s` buffer, but ramped up conservatively (`416.0 kbps` average), under-utilizing available capacity (`20.8%`).
- **Throughput-Based** achieved slightly higher bitrate (`474.4 kbps`) than BOLA, but suffered `1` stall and `6` switches, dropping its QoE to `-1.051`.

### 5.2 Step-Down Bandwidth (4 Mbps to 600 kbps)
- **BOLA** (`QoE = -2.304`) and **Throughput-Based** (`QoE = -2.362`) performed nearly identically, limiting stalls to `2` and bitrate switches to `3` while sustaining `707.7 kbps` and `658.6 kbps`, respectively.
- **Dynamic ABR** achieved the highest average bitrate (`725.9 kbps`), but its aggressive quality selection during the 4 Mbps phase left a smaller buffer cushion (`9.54 s`) when bandwidth plunged to `600 kbps`, resulting in `4` stalls and the lowest QoE (`-5.298`).

### 5.3 Oscillating Bandwidth (4 Mbps / 600 kbps)
- **BOLA** achieved the best Composite QoE (`-2.462`) despite recording `7` switches and the lowest mean bitrate (`573.4 kbps`), because it restricted stalls to `2`—and rebuffering carries the heaviest penalty in viewer QoE.
- **Throughput-Based** (`638.3 kbps`, `5` switches) and **Dynamic ABR** (`612.6 kbps`, `6` switches) pushed higher bitrates during the 4 Mbps peaks, but each incurred `3` stalls during the 600 kbps troughs, reducing their QoE to `-3.888` and `-3.923`.

---

## 6. Packet Capture Evidence (Wireshark Analysis)
Packet captures stored in `captures/` (`*.pcapng`) confirm end-to-end MPEG-DASH operation over HTTP/TCP (Port 80) between the Windows client (`172.24.144.1`) and Nginx server (`172.24.151.242`):
1. Initial `HTTP GET /dash/manifest.mpd` followed by sequential 4-second `.m4s` segment requests.
2. Live stream index transitions (`chunk-stream4` down to `chunk-stream0`) verifying adaptive bitrate reduction when Linux `tc` drops link capacity.
3. Wireshark I/O throughput graphs matching the applied `tc` bandwidth shaping profile.

![HTTP Segment Requests](captures/http_segments.png)
![Wireshark Step-Down IO Graph](captures/io_graph_stepdown.png)

---

## 7. Conclusion
No single ABR algorithm dominates every network regime. **Dynamic ABR** is superior on steady links where rapid convergence maximizes video quality (`1443.2 kbps`, `0` stalls). However, under abrupt drops and severe oscillations, **BOLA's buffer-driven conservatism** protects playback continuity by minimizing stalls, resulting in superior overall Composite QoE.
