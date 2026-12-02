#!/bin/bash
IFACE=${1:-lo}
sudo tc qdisc del dev $IFACE root 2>/dev/null
sudo tc qdisc add dev $IFACE root tbf rate 4mbit burst 32kbit latency 400ms
echo "[OSCILLATING] Starting oscillation (Ctrl+C to stop)..."
for i in {1..5}; do
    echo "Cycle $i: 4 Mbps (20s)"
    sudo tc qdisc change dev $IFACE root tbf rate 4mbit burst 32kbit latency 400ms
    sleep 20
    echo "Cycle $i: 600 kbps (20s)"
    sudo tc qdisc change dev $IFACE root tbf rate 600kbit burst 32kbit latency 400ms
    sleep 20
done
