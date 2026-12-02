#!/bin/bash
IFACE=${1:-lo}
sudo tc qdisc del dev $IFACE root 2>/dev/null
echo "[STABLE] Setting constant bandwidth to 2 Mbps on $IFACE..."
sudo tc qdisc add dev $IFACE root tbf rate 2mbit burst 32kbit latency 400ms
