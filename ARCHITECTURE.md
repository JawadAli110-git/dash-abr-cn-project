# System Architecture & Addressing Plan

## 1. Network Topology Diagram

```text
+-------------------------------------------------------------------+
|                   Windows Host (Client Machine)                   |
|  Browser: Chrome/Edge running dash.js v4.7.4 Adaptive Player      |
|  Interface: vEthernet (WSL)                                       |
|  IP Address: 172.24.144.1                                       |
|  Ephemeral Client Ports: TCP 49152-65535                          |
+-------------------------------------------------------------------+
                                 |
                                 |  Virtual Routed Link (WSL2 Virtual Switch)
                                 |  Server CIDR: 172.24.151.242/20
                                 |  Traffic Control (tc tbf) on eth0 egress
                                 v
+-------------------------------------------------------------------+
|              Ubuntu on WSL2 (Streaming Server & Shaper)           |
|  Interface: eth0                                                  |
|  IP Address: 172.24.151.242                                     |
|  Services:                                                        |
|    - Nginx HTTP/1.1 Server (TCP Port 80)                          |
|    - Linux Traffic Control (tc / TBF qdisc on eth0)               |
|    - FFmpeg Offline Encoder & DASH Packager                       |
|    - Media Root: /var/www/html/dash/ (manifest.mpd + *.m4s)       |
+-------------------------------------------------------------------+
```

## 2. Addressing Plan

| Device / Node | Role | OS / Platform | Interface | IP Address | CIDR / Subnet | Default Gateway |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Client Host** | dash.js Adaptive Player & Metrics Collector | Windows 10/11 | vEthernet (WSL) | 172.24.144.1 | 172.24.151.242/20 | Local Virtual Switch |
| **Streaming Server** | Nginx HTTP Server & Linux tc Shaper | Ubuntu (WSL2) | eth0 | 172.24.151.242 | 172.24.151.242/20 | 172.24.144.1 |

## 3. Ports and Protocols

| Service / Component | Protocol | Port | Direction | Purpose |
| :--- | :--- | :-: | :--- | :--- |
| **Nginx Web Server** | HTTP / TCP | 80 | Client to Server | Serves index.html, manifest.mpd, and 4s .m4s segments |
| **dash.js Player** | HTTP / TCP | Ephemeral (49152-65535) | Client to Server | Fetches manifest and adaptive video/audio chunks |
| **Linux tc (tbf)** | L2/L3 Queuing | Interface-level (eth0) | Server Egress | Shapes bandwidth: Stable (2M), Step-Down (4M to 600k), Oscillating (4M/600k) |
| **Packet Capture (tcpdump)** | Raw Capture | tcp port 80 | eth0 | Captures HTTP GET requests, TCP throughput, and segment switching |

## 4. End-to-End Communication Flow

1. **Offline Encoding & DASH Packaging (FFmpeg):** input.mp4 is transcoded into 5 H.264 representations (300k, 700k, 1500k, 2500k, 4000k) + AAC audio (128k), segmented into 4-second .m4s chunks, and indexed in manifest.mpd.
2. **Player Load:** Windows browser requests http://172.24.151.242/ on TCP Port 80; Nginx returns index.html with dash.js.
3. **Manifest Fetch:** dash.js sends HTTP GET /dash/manifest.mpd; Nginx replies 200 OK with the XML manifest.
4. **Bandwidth Emulation (tc):** Bash scripts apply a Token Bucket Filter (tbf) qdisc on eth0 egress to throttle outgoing traffic toward 172.24.144.1.
5. **Adaptive Segment Streaming:** Every ~4 seconds, the selected ABR algorithm (abrThroughput, abrBola, or abrDynamic) evaluates throughput/buffer and issues HTTP GET /dash/chunk-streamX-XXXXX.m4s.
6. **Telemetry & Analysis:** The client logs bitrate, buffer, stalls, and switches every 1 second and exports CSV files processed by analyze_dash.py.
