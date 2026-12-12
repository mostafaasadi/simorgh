<h1><img src="static/simorgh.png" width="56" height="56" alt="" align="absmiddle" />&nbsp; Simorgh</h1>

> چون نگه کردند آن سی مرغ زود  
> بی‌شک این سی مرغ آن سیمرغ بود  
>
> خویش را دیدند سیمرغ تمام  
> بود خود سیمرغ سی مرغ مدام  
>
> بود این یک آن و آن یک بود این  
> در همه عالم کسی نشنود این

*Simorgh* is a legendary bird in Persian mythology and a profound symbol in Persian mysticism. In Attar's *The Conference of the Birds*, its name unfolds as a play on words: *Si Morgh* (سی مرغ), meaning “thirty birds.”

At the end of their journey, the birds discover the Simorgh as a reflection of their collective existence. This mystical allegory points beyond self-discovery, towards *Haq Ta'ala* — the Divine, the ultimate Truth.

---

**Simorgh** is a mobile-first, self-hosted dashboard for monitoring an RTL-SDR ADS-B receiver. It brings together live aircraft information, receiver statistics, and system health in one lightweight interface, built around [readsb](https://github.com/wiedehopf/readsb), [tar1090](https://github.com/wiedehopf/tar1090), and [graphs1090](https://github.com/wiedehopf/graphs1090).

## Features

- Live aircraft cards with altitude, speed, heading, distance, and signal trends
- Recent aircraft session list with per-visit statistics and profile charts
- Receiver, session, and system health statistics in a single view
- Service monitoring and control for readsb, tar1090, and graphs1090
- One-click access to tar1090 maps, track history, heatmap, and replay
- Mobile-first and fully local — no cloud services or external requests
- Optional SSD1306 OLED hardware display

## Screenshots

<table>
  <tr>
    <td width="33%" align="center">
      <a href="docs/screenshots/dashboard.png">
        <img src="docs/screenshots/dashboard.png" alt="Full dashboard" width="300">
      </a>
      <br>
      <sub><b>Full dashboard</b></sub>
    </td>
    <td width="33%" align="center">
      <a href="docs/screenshots/active-aircraft.png">
        <img src="docs/screenshots/active-aircraft.png" alt="Active aircraft cards" width="300">
      </a>
      <br>
      <sub><b>Active aircraft</b></sub>
    </td>
    <td width="33%" align="center">
      <a href="docs/screenshots/visit-profile.png">
        <img src="docs/screenshots/visit-profile.png" alt="Expanded visit profile" width="300">
      </a>
      <br>
      <sub><b>Visit profile</b></sub>
    </td>
  </tr>
</table>

## Requirements

Simorgh is designed to run locally on a Linux-based system, including Raspberry Pi.

Before installing Simorgh, make sure you have:

- Python 3.9+
- [readsb](https://github.com/wiedehopf/readsb) or dump1090-fa
- [tar1090](https://github.com/wiedehopf/tar1090)

**Optional:** [graphs1090](https://github.com/wiedehopf/graphs1090) for receiver performance graphs.

For a convenient readsb and tar1090 setup, you can use [wiedehopf's automatic installation script](https://github.com/wiedehopf/adsb-wiki/wiki/Automatic-installation-for-readsb).

## Installation

Clone the repository and create a virtual environment:

```bash
git clone https://github.com/mostafaasadi/simorgh.git
cd simorgh

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

## Configuration

Simorgh uses an optional local `config.json` file for customization. If the file is absent, default settings are used.

Create `config.json` in the project directory:

```json
{
  "runtime_dirs": ["/run/readsb", "/run/dump1090-fa"],
  "decoder_service": "auto",
  "decoder_candidates": ["readsb", "dump1090-fa"],
  "monitored_services": ["tar1090", "graphs1090"],
  "controllable_services": ["tar1090", "graphs1090"],
  "service_probe_urls": {
    "tar1090": "http://127.0.0.1/tar1090/",
    "graphs1090": "http://127.0.0.1/graphs1090/"
  },
  "tar1090_base_url": "/tar1090/",
  "receiver_lat": 0.0,
  "receiver_lon": 0.0,
  "watch_interval": 10,
  "recent_max_entries": 20,
  "recent_visit_gap": 900
}
```

Set `receiver_lat` and `receiver_lon` to your receiver's coordinates to enable aircraft distance calculations.

The Recent Aircraft list and Last Traffic information are kept in memory and reset when the application restarts. No historical data is written to disk.

## Running as a Service

You can run Simorgh directly with Uvicorn:

```bash
source venv/bin/activate
uvicorn app:app --host 127.0.0.1 --port 8000
```

For continuous operation, create a systemd service:

```ini
[Unit]
Description=Simorgh ADS-B Dashboard
After=network.target readsb.service

[Service]
User=YOUR_USERNAME
WorkingDirectory=/home/YOUR_USERNAME/simorgh
ExecStart=/home/YOUR_USERNAME/simorgh/venv/bin/uvicorn app:app --host 127.0.0.1 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start it:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now simorgh
```

Open the dashboard at:

```text
http://127.0.0.1:8000/simorgh/
```

To access it from other devices on your network, configure the service to listen on `0.0.0.0` instead of `127.0.0.1`.

You can also serve Simorgh alongside tar1090 using a reverse proxy such as Lighttpd.

## Optional Hardware Display

Simorgh also includes an optional SSD1306 128×64 OLED display implementation for showing receiver information on a small physical screen.

This is a separate add-on: the web dashboard works independently, and no OLED display or Raspberry Pi is required to use Simorgh.

The display implementation and setup instructions are available in [`displays/ssd1306_128x64`](displays/ssd1306_128x64/).

<!-- ![Simorgh OLED display](docs/images/oled-display.jpg) -->

## Credits

Simorgh uses the following open-source projects and libraries:

- [readsb](https://github.com/wiedehopf/readsb)
- [tar1090](https://github.com/wiedehopf/tar1090)
- [graphs1090](https://github.com/wiedehopf/graphs1090)
- [Chart.js](https://www.chartjs.org/)
- [Lucide](https://lucide.dev/)
- [Flag Icons](https://github.com/lipis/flag-icons/)
