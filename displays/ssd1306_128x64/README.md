# Simorgh OLED Monitor · SSD1306 128×64

Optional physical display for [Simorgh](../../README.md). It polls the panel API and mirrors receiver status on a 128×64 I²C OLED. The web dashboard works independently — this add-on is not required.

## What it shows

- **Traffic** — when aircraft are active, cycles through them: callsign, type, ALT/SPD, DIST/SQK, RSSI, SNR
- **Idle** — when the sky is empty, rotates three pages: RF stats, system health, session totals
- **Alert** — blinks a full-screen plane icon when a new aircraft appears
- **Offline** — shows an `API UNREACHABLE` notice and keeps retrying

## Requirements

- SSD1306 128×64 OLED on I²C (other resolutions are rejected at startup)
- Python 3.10+
- I²C enabled on the host
- A running Simorgh instance

## Wiring (Raspberry Pi)

| OLED | Pi pin |
| --- | --- |
| VCC | 3.3V (pin 1) |
| GND | GND (pin 6) |
| SDA | GPIO2 (pin 3) |
| SCL | GPIO3 (pin 5) |

## Install

```bash
sudo raspi-config nonint do_i2c 0
sudo apt install -y i2c-tools fonts-dejavu-core
i2cdetect -y 1
```

Note the address shown (`0x3C` or `0x3D`), then install the dependencies into the same virtualenv Simorgh uses:

```bash
cd ~/simorgh
source venv/bin/activate
pip install -r displays/ssd1306_128x64/requirements.txt
```

`fonts-dejavu-core` provides DejaVu Sans Mono. Without it the script falls back to Pillow's built-in font, which is much smaller.

## Run

```bash
python displays/ssd1306_128x64/monitor.py
```

The default API URL assumes Simorgh is served through a reverse proxy on port 80. If you run Uvicorn directly, point it at port 8000:

```bash
python displays/ssd1306_128x64/monitor.py \
  --api-url http://127.0.0.1:8000/simorgh/api/panel
```

## Configuration

Every flag can also be set as an environment variable.

| Flag | Environment variable | Default |
| --- | --- | --- |
| `--api-url` | `SIMORGH_API_URL` | `http://127.0.0.1/simorgh/api/panel` |
| `--i2c-port` | `SIMORGH_I2C_PORT` | `1` |
| `--i2c-address` | `SIMORGH_I2C_ADDRESS` | `0x3C` |
| `--poll-interval` | `SIMORGH_POLL_INTERVAL` | `2.0` |
| `--page-rotate` | `SIMORGH_PAGE_ROTATE` | `6.0` |
| `--aircraft-rotate` | `SIMORGH_AIRCRAFT_ROTATE` | `4.0` |
| `--blink-count` | `SIMORGH_BLINK_COUNT` | `3` |
| `--blink-interval` | `SIMORGH_BLINK_INTERVAL` | `0.25` |
| `--timeout` | `SIMORGH_REQUEST_TIMEOUT` | `3.0` |

Intervals are in seconds. The plane alert fires only for aircraft that were absent on the previous poll, so it stays quiet at startup.

## Run as a service

Edit `simorgh-monitor.service` and replace `User`, `WorkingDirectory` and the two `/PATH/TO/` placeholders with your own values, then:

```bash
sudo cp simorgh-monitor.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now simorgh-monitor
```

Logs:

```bash
journalctl -u simorgh-monitor -f
```

## Notes

- Read-only: the monitor never writes to disk and never controls services.
- If the display stays blank, check the I²C address and that `i2cdetect` sees the device.
- If it shows `API UNREACHABLE`, verify the API URL responds: `curl -s <api-url> | head`.
