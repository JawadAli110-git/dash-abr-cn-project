#!/bin/bash
IFACE=${1:-lo}
sudo tc qdisc del dev $IFACE root 2>/dev/null
echo "[STEP-DOWN] Starting at 4 Mbps for 45 seconds..."
sudo tc qdisc add dev $IFACE root tbf rate 4mbit burst 32kbit latency 400ms
sleep 45
echo "[STEP-DOWN] Dropping bandwidth to 600 kbps..."
sudo tc qdisc change dev $IFACE root tbf rate 600kbit burst 32kbit latency 400ms
