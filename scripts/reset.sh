#!/bin/bash
IFACE=${1:-lo}
sudo tc qdisc del dev $IFACE root 2>/dev/null
echo "[RESET] Traffic control rules cleared on $IFACE"
