#!/usr/bin/env bash
# Usage: ./setup_can.sh [vcan0|can0]
# For can0, first add to /boot/firmware/config.txt and reboot
# (set oscillator and interrupt GPIO to match your module and wiring):
#   dtparam=spi=on
#   dtoverlay=mcp2515-can0,oscillator=8000000,interrupt=25
set -e
IF=${1:-vcan0}
if [[ $IF == vcan* ]]; then
  sudo modprobe vcan
  ip link show "$IF" >/dev/null 2>&1 || sudo ip link add dev "$IF" type vcan
  sudo ip link set "$IF" up
else
  sudo ip link set "$IF" down
  sudo ip link set "$IF" up type can bitrate 500000 restart-ms 100
fi
ip -details link show "$IF"
