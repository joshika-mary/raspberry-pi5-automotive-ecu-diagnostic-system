# Installation Guide
1. `sudo apt install can-utils python3-venv git`
2. Clone the repo, create a venv, `pip install -r requirements.txt`.
3. Hardware only: add to `/boot/firmware/config.txt`, then reboot (match oscillator and interrupt pin to your module):
   `dtparam=spi=on` and `dtoverlay=mcp2515-can0,oscillator=8000000,interrupt=25`
4. Bring up the interface with `raspberry_pi/can_configuration/setup_can.sh can0` (or `vcan0`).
5. Arduino: install libraries "mcp2515" (autowp) and "DHT sensor library", set `CRYSTAL`, upload.
