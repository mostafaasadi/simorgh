import os
import time
import json
import argparse
import urllib.request
import urllib.error

from PIL import Image, ImageDraw, ImageFont
from luma.core.interface.serial import i2c
from luma.oled.device import ssd1306

EXPECTED_SIZE = (128, 64)
DEFAULT_API_URL = "http://127.0.0.1/simorgh/api/panel"
DEFAULT_FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_SIZE = 10
LINE_STEP = 12
ICON_X = 2
TEXT_X = 15


def init_display(i2c_port: int, i2c_address: int):
    serial = i2c(port=i2c_port, address=i2c_address)
    device = ssd1306(serial)

    if tuple(device.size) != EXPECTED_SIZE:
        raise RuntimeError(
            f"Unsupported display size {device.size}; expected {EXPECTED_SIZE}"
        )

    try:
        font = ImageFont.truetype(DEFAULT_FONT_PATH, FONT_SIZE)
    except OSError:
        font = ImageFont.load_default()

    return device, font


def fetch_panel(url: str, timeout: float) -> dict | None:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        return None


def fmt_val(val, suffix="", default="-") -> str:
    if val is None or val == "":
        return default
    return f"{val}{suffix}"


def draw_icon(draw: ImageDraw.ImageDraw, icon_name: str, x: int, y: int):
    cy = y + 5
    if icon_name == "plane":
        draw.polygon(
            [
                (x + 5, y + 1),
                (x + 7, y + 4),
                (x + 10, y + 5),
                (x + 10, y + 6),
                (x + 6, y + 6),
                (x + 6, y + 8),
                (x + 8, y + 9),
                (x + 8, y + 10),
                (x + 5, y + 9),
                (x + 2, y + 10),
                (x + 2, y + 9),
                (x + 4, y + 8),
                (x + 4, y + 6),
                (x, y + 6),
                (x, y + 5),
                (x + 3, y + 4),
            ],
            fill=255,
        )
    elif icon_name == "alt":
        draw.line([(x + 5, y + 1), (x + 5, y + 9)], fill=255)
        draw.line([(x + 2, y + 4), (x + 5, y + 1), (x + 8, y + 4)], fill=255)
    elif icon_name == "dist":
        draw.line([(x + 1, cy), (x + 9, cy)], fill=255)
        draw.line([(x + 3, cy - 2), (x + 1, cy), (x + 3, cy + 2)], fill=255)
        draw.line([(x + 7, cy - 2), (x + 9, cy), (x + 7, cy + 2)], fill=255)
    elif icon_name == "signal":
        draw.rectangle([(x + 1, y + 7), (x + 2, y + 9)], fill=255)
        draw.rectangle([(x + 4, y + 5), (x + 5, y + 9)], fill=255)
        draw.rectangle([(x + 7, y + 2), (x + 8, y + 9)], fill=255)
    elif icon_name == "rate":
        draw.line([(x + 1, y + 8), (x + 4, y + 5), (x + 6, y + 7), (x + 9, y + 2)], fill=255)
    elif icon_name == "clock":
        draw.ellipse([(x + 1, y + 1), (x + 9, y + 9)], outline=255)
        draw.line([(x + 5, y + 5), (x + 5, y + 3)], fill=255)
        draw.line([(x + 5, y + 5), (x + 7, y + 5)], fill=255)
    elif icon_name == "node":
        draw.rectangle([(x + 2, y + 2), (x + 8, y + 8)], outline=255)
        draw.point([(x + 5, y + 5)], fill=255)
    elif icon_name == "temp":
        draw.line([(x + 5, y + 2), (x + 5, y + 6)], fill=255)
        draw.ellipse([(x + 3, y + 6), (x + 7, y + 10)], outline=255, fill=255)
    elif icon_name == "cpu":
        draw.rectangle([(x + 3, y + 3), (x + 7, y + 7)], outline=255)
        draw.line([(x + 5, y + 1), (x + 5, y + 2)], fill=255)
        draw.line([(x + 5, y + 8), (x + 5, y + 9)], fill=255)
        draw.line([(x + 1, y + 5), (x + 2, y + 5)], fill=255)
        draw.line([(x + 8, y + 5), (x + 9, y + 5)], fill=255)
    elif icon_name == "ram":
        draw.rectangle([(x + 1, y + 3), (x + 9, y + 7)], outline=255)
        draw.line([(x + 3, y + 4), (x + 3, y + 6)], fill=255)
        draw.line([(x + 5, y + 4), (x + 5, y + 6)], fill=255)
        draw.line([(x + 7, y + 4), (x + 7, y + 6)], fill=255)
    elif icon_name == "alert":
        draw.polygon([(x + 5, y + 1), (x + 9, y + 9), (x + 1, y + 9)], outline=255)
        draw.line([(x + 5, y + 4), (x + 5, y + 6)], fill=255)
        draw.point([(x + 5, y + 8)], fill=255)


def render_plane_alert(device, visible: bool):
    img = Image.new("1", device.size, 0)
    if visible:
        draw = ImageDraw.Draw(img)
        plane_poly = [
            (64, 6),
            (72, 22),
            (114, 34),
            (114, 41),
            (73, 35),
            (73, 49),
            (88, 56),
            (88, 60),
            (64, 56),
            (40, 60),
            (40, 56),
            (55, 49),
            (55, 35),
            (14, 41),
            (14, 34),
            (56, 22),
        ]
        draw.polygon(plane_poly, fill=255)
    device.display(img)


def build_aircraft_rows(ac: dict, idx: int, total: int, snr_db) -> list[tuple[str, str]]:
    ident = ac.get("flight") or ac.get("registration") or ac.get("hex") or "UNKNOWN"
    ident = str(ident).strip()
    ac_type = fmt_val(ac.get("aircraft_type"), default="????")

    alt = fmt_val(ac.get("alt_m"), "m")
    spd = fmt_val(ac.get("speed_kmh"), "k")
    dist = fmt_val(ac.get("distance_km"), "km")
    rssi = fmt_val(ac.get("rssi_db"), "dB")
    squawk = fmt_val(ac.get("squawk"))
    snr_str = f"{snr_db:.1f}dB" if isinstance(snr_db, (int, float)) else "-"

    return [
        ("plane", f"{idx + 1}/{total} {ident} [{ac_type}]"),
        ("alt", f"ALT:{alt} SPD:{spd}"),
        ("dist", f"DIST:{dist} SQK:{squawk}"),
        ("signal", f"RSSI:{rssi}"),
        ("signal", f"SNR:{snr_str}"),
    ]


def build_idle_rows(data: dict, page_idx: int) -> list[tuple[str, str]]:
    sys_info = data.get("system") or {}
    rcv = data.get("receiver") or {}
    svc = data.get("service") or {}
    sdr = rcv.get("rtl_sdr") or {}
    recent = data.get("recent") or []

    if page_idx == 0:
        msg_hr = fmt_val(rcv.get("messages_per_hour"), "/h")
        max_dist = fmt_val(rcv.get("max_distance_km"), "km")
        snr = rcv.get("snr_db")
        snr_str = f"{snr:.1f}dB" if isinstance(snr, (int, float)) else "-"
        last_tr = fmt_val(rcv.get("last_traffic"))

        return [
            ("signal", "SIMORGH RF"),
            ("rate", f"RATE: {msg_hr}"),
            ("dist", f"MAX : {max_dist}"),
            ("signal", f"SNR : {snr_str}"),
            ("clock", f"LAST: {last_tr}"),
        ]

    if page_idx == 1:
        svc_name = svc.get("name") or "svc"
        svc_ok = "UP" if svc.get("active") else "DOWN"
        sdr_ok = "OK" if sdr.get("status") == "connected" else "ERR"

        cpu_t = sys_info.get("cpu_temp")
        cpu_u = sys_info.get("cpu_usage")
        ram_u = sys_info.get("ram_usage")

        t_str = f"{cpu_t:.1f}C" if isinstance(cpu_t, (int, float)) else "-"
        c_str = f"{cpu_u:.0f}%" if isinstance(cpu_u, (int, float)) else "-"
        r_str = f"{ram_u:.0f}%" if isinstance(ram_u, (int, float)) else "-"

        return [
            ("node", f"SIMORGH {svc_name}:{svc_ok}"),
            ("signal", f"SDR : {sdr_ok}"),
            ("temp", f"TEMP: {t_str}"),
            ("cpu", f"CPU : {c_str}"),
            ("ram", f"RAM : {r_str}"),
        ]

    last_ac = recent[0] if len(recent) > 0 and isinstance(recent[0], dict) else {}
    last_ident = (
        last_ac.get("flight")
        or last_ac.get("registration")
        or last_ac.get("hex")
        or "-"
    )
    last_ident = str(last_ident).strip()
    last_type = fmt_val(last_ac.get("aircraft_type"), default="-")
    last_alt = fmt_val(last_ac.get("max_alt_m"), "m")
    msgs_total = fmt_val(rcv.get("messages_total"))

    return [
        ("plane", f"SIMORGH {last_ident}"),
        ("node", f"TYPE: {last_type}"),
        ("alt", f"MAXA: {last_alt}"),
        ("rate", f"MSGS: {msgs_total}"),
        ("signal", f"TRKS: {fmt_val(rcv.get('tracks_all'))}"),
    ]


def build_error_rows() -> list[tuple[str, str]]:
    return [
        ("alert", "SIMORGH"),
        ("alert", "API UNREACHABLE"),
        ("node", "Check /api/panel"),
        ("signal", "or network link"),
        ("clock", "Retrying..."),
    ]


def render_rows(device, font, rows: list[tuple[str, str]]):
    img = Image.new("1", device.size, 0)
    draw = ImageDraw.Draw(img)
    y = 1
    for icon_name, text in rows[:5]:
        draw_icon(draw, icon_name, ICON_X, y)
        draw.text((TEXT_X, y), text[:19], font=font, fill=255)
        y += LINE_STEP
    device.display(img)


def parse_args():
    parser = argparse.ArgumentParser(description="Simorgh SSD1306 128x64 OLED monitor")
    parser.add_argument(
        "--api-url",
        default=os.getenv("SIMORGH_API_URL", DEFAULT_API_URL),
    )
    parser.add_argument(
        "--i2c-port",
        type=int,
        default=int(os.getenv("SIMORGH_I2C_PORT", "1")),
    )
    parser.add_argument(
        "--i2c-address",
        type=lambda x: int(x, 0),
        default=int(os.getenv("SIMORGH_I2C_ADDRESS", "0x3C"), 0),
    )
    parser.add_argument(
        "--poll-interval",
        type=float,
        default=float(os.getenv("SIMORGH_POLL_INTERVAL", "2.0")),
    )
    parser.add_argument(
        "--page-rotate",
        type=float,
        default=float(os.getenv("SIMORGH_PAGE_ROTATE", "6.0")),
    )
    parser.add_argument(
        "--aircraft-rotate",
        type=float,
        default=float(os.getenv("SIMORGH_AIRCRAFT_ROTATE", "4.0")),
    )
    parser.add_argument(
        "--blink-count",
        type=int,
        default=int(os.getenv("SIMORGH_BLINK_COUNT", "3")),
    )
    parser.add_argument(
        "--blink-interval",
        type=float,
        default=float(os.getenv("SIMORGH_BLINK_INTERVAL", "0.25")),
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=float(os.getenv("SIMORGH_REQUEST_TIMEOUT", "3.0")),
    )
    return parser.parse_args()


def play_plane_blink(device, blink_count: int, blink_interval: float):
    for _ in range(max(1, blink_count)):
        render_plane_alert(device, True)
        time.sleep(blink_interval)
        render_plane_alert(device, False)
        time.sleep(blink_interval)


def main():
    args = parse_args()
    device, font = init_display(args.i2c_port, args.i2c_address)

    last_data = None
    last_fetch = 0.0
    prev_active_hexes: set[str] = set()
    start_time = time.monotonic()

    while True:
        now = time.monotonic()
        if now - last_fetch >= args.poll_interval:
            fetched = fetch_panel(args.api_url, args.timeout)
            if fetched is not None:
                ac_block = fetched.get("aircraft") or {}
                items = ac_block.get("items") or []
                current_hexes = {
                    str(item.get("hex")).strip()
                    for item in items
                    if isinstance(item, dict) and item.get("hex")
                }
                new_hexes = current_hexes - prev_active_hexes
                if new_hexes and last_data is not None:
                    play_plane_blink(device, args.blink_count, args.blink_interval)
                prev_active_hexes = current_hexes
                last_data = fetched
            last_fetch = now

        if last_data is None:
            rows = build_error_rows()
        else:
            ac_block = last_data.get("aircraft") or {}
            items = ac_block.get("items") or []
            active_count = ac_block.get("active_count")
            if not isinstance(active_count, int):
                active_count = len(items)

            snr_db = (last_data.get("receiver") or {}).get("snr_db")

            if active_count > 0 and len(items) > 0:
                ac_idx = int((now - start_time) // args.aircraft_rotate) % len(items)
                rows = build_aircraft_rows(items[ac_idx], ac_idx, len(items), snr_db)
            else:
                page_idx = int((now - start_time) // args.page_rotate) % 3
                rows = build_idle_rows(last_data, page_idx)

        render_rows(device, font, rows)
        time.sleep(min(0.5, args.poll_interval))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
