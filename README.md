# Adaptive Bitrate Video Streaming with DASH: Throughput-Based vs Buffer-Based ABR

**Course:** CS3001 Computer Networks (Fall 2026)  
**Group Members:**
- **Jawad Ali** (24K-0907) — Multi-Bitrate Encoding (F1), DASH Segmentation & MPD (F2), Nginx Server (F3), Linux tc Bandwidth Control (F4)
- **Adeel Rehman** (24K-0910) — dash.js Player (F5), ABR Strategy Configuration (F6), Real-Time Metrics Collection (F7), Automated Result Analysis (F8)

## Overview
This project implements and evaluates a local **MPEG-DASH** streaming testbed comparing **Throughput-Based** (abrThroughput), **BOLA / Buffer-Based** (abrBola), and **Dynamic** (abrDynamic) ABR strategies across **Stable**, **Step-Down**, and **Oscillating** network conditions.

## Repository Structure
- CN_project_proposal.pdf — Project Proposal
- ARCHITECTURE.md — Network Topology, Addressing Plan, Ports, and Flows
- TECHNICAL_REPORT.md — Experimental Evaluation, Results Table, and Analysis
- AI_USE_DISCLOSURE.md — AI Assistance Disclosure
- index.html — dash.js Adaptive Video Player with Live Metrics & CSV Export
- analyze_dash.py — Automated QoE Calculation & Graph Generation Script
- scripts/ — Linux tc scripts (stable.sh, stepdown.sh, oscillating.sh, reset.sh)
- results/ — Exported CSV experiment logs
- graphs/ — Generated time-series and comparison charts (*.png) and qoe_summary.csv
- captures/ — Wireshark .pcapng packet captures and annotated screenshots

## Setup & Reproducibility

### 1. Install Dependencies (Ubuntu WSL2)
```bash
sudo apt update
sudo apt install -y ffmpeg nginx iproute2 tcpdump python3-pandas python3-matplotlib
```

### 2. Encode Video & Generate DASH Segments
Place a 3-5 minute video as input.mp4 in the project root, then run:
```bash
mkdir -p dash_output
ffmpeg -i input.mp4 \
  -map 0:v -map 0:v -map 0:v -map 0:v -map 0:v -map 0:a \
  -c:v libx264 -preset veryfast -keyint_min 48 -g 48 -sc_threshold 0 \
  -b:v:0 300k  -s:v:0 426x240 \
  -b:v:1 700k  -s:v:1 640x360 \
  -b:v:2 1500k -s:v:2 854x480 \
  -b:v:3 2500k -s:v:3 1280x720 \
  -b:v:4 4000k -s:v:4 1920x1080 \
  -c:a aac -b:a 128k \
  -use_timeline 1 -use_template 1 \
  -seg_duration 4 \
  -adaptation_sets "id=0,streams=v id=1,streams=a" \
  -f dash dash_output/manifest.mpd
```

### 3. Configure & Start Nginx
```bash
sudo mkdir -p /var/www/html/dash
sudo cp -r dash_output/* /var/www/html/dash/
sudo cp index.html /var/www/html/index.html
sudo service nginx restart
hostname -I
```

### 4. Run Experiments
1. Open http://<WSL_IP> in Chrome/Edge (do not use localhost, as it bypasses eth0).
2. Press F12 -> Network -> enable Disable cache.
3. Run a bandwidth profile from scripts/:
```bash
cd scripts
./reset.sh eth0
./stable.sh eth0
```
4. Immediately select the ABR strategy in the browser and click Load / Restart Video.
5. After 2-3 minutes, click Export CSV and save in results/ as <profile>_<strategy>.csv.
6. Clear limits after testing: ./reset.sh eth0.

### 5. Generate Metrics & Graphs
```bash
python3 analyze_dash.py
```
