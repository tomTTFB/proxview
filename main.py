import os
from dotenv import load_dotenv
from proxmoxer import ProxmoxAPI

from PIL import Image, ImageDraw, ImageFont
from datetime import datetime

load_dotenv()

width = int(os.getenv("WIDTH"))
height = int(os.getenv("HEIGHT"))
name = os.getenv("NAME")

proxmox = ProxmoxAPI(
    os.getenv("PVE_HOST"),
    user=os.getenv("PVE_USER"),
    token_name=os.getenv("PVE_TOKEN_NAME"),
    token_value=os.getenv("PVE_TOKEN_VALUE"),
    verify_ssl=False
)

def ram_usage_colour(usage):
    if usage >= 0.85:
        return "#e06c75"
    elif usage >= 0.65:
        return "#e5c07b"
    elif usage >= 0.10:
        return "#7ec699"
    else:
        return "#3f8b4d"

resources = proxmox.cluster.resources.get()
img = Image.new("RGB", (width, height), "#111418")

nodes = [r for r in resources if r["type"] == "node"]
nodes = sorted(nodes, key=lambda n: n["node"])

guests = [r for r in resources if r["type"] in ("qemu", "lxc")]
guests = sorted(guests, key=lambda g: (g["status"] == "running", g["vmid"]))

storages = [r for r in resources if r["type"] == "storage"]
storages = sorted(storages, key=lambda s: s["id"])

running = [g for g in guests if g["status"] == "running"]

draw = ImageDraw.Draw(img)

f_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 80)
f_subtitle = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 60)
f_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 45)
f_label = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 35)
f_tiny = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 28)

# title
draw.text((50, 50), "Proxview", font=f_title, fill="white")

# subtitle
summary = f"{name}: {len(nodes)} nodes with {len(running)}/{len(guests)} guests running"
draw.text((50, 150), summary, font=f_small, fill="#7d8590")

# time
now = datetime.now().strftime("%H:%M")
draw.text((width - 50, 50), now, font=f_title, fill="white", anchor="ra")

# Node Card
x, y = 50, 250
card_width, card_height = 720, 300

max_nodes = 3
shown = nodes[:max_nodes]
hidden = len(nodes) - len(shown)

for n in shown:
    cpu = n["cpu"]
    ram = n["mem"] / n["maxmem"]
    days = int(n["uptime"] // 86400)
    hours = int((n["uptime"] % 86400) // 3600)

    draw.rounded_rectangle((x, y, x + card_width, y + card_height), radius=2, fill="#1a1f26")

    # Name
    draw.text((x + 40, y + 30), n["node"], font=f_subtitle, fill="white")

    # Uptime
    if days:
        uptime = f"{days}d {hours}h"
    else:
        uptime = f"{hours}h"
    draw.text((x + card_width - 40, y + 45), uptime, font=f_label, fill="#7d8590", anchor="ra")

    # CPU
    draw.text((x + 40, y + 115), "CPU", font=f_label, fill="#7d8590")
    draw.text((x + card_width - 40, y + 115), f"{cpu * 100:.0f}%", font=f_label, fill="white", anchor="ra")

    draw.rounded_rectangle((x + 40, y + 160, x + card_width - 40, y + 180), radius=0, fill="#2a2f36")
    draw.rounded_rectangle((x + 40, y + 160, x + 40 + (card_width - 80) * cpu, y + 180), radius=0, fill=ram_usage_colour(cpu))

    # RAM
    draw.text((x + 40, y + 205), "RAM", font=f_label, fill="#7d8590")
    draw.text((x + card_width - 40, y + 205), f"{ram * 100:.0f}%", font=f_label, fill="white", anchor="ra")

    draw.rounded_rectangle((x + 40, y + 250, x + card_width - 40, y + 270), radius=0, fill="#2a2f36")
    draw.rounded_rectangle((x + 40, y + 250, x + 40 + (card_width - 80) * ram, y + 270), radius=0, fill=ram_usage_colour(ram))

    y += card_height + 40

if hidden:
    draw.text((x + 40, y), f"+{hidden} more nodes", font=f_label, fill="#7d8590")
    y+=60

# Guests Card

guests_x = 50 + card_width + 40
guests_y = 250

panel_width = width - 50 - guests_x
panel_height = 1130 - guests_y

draw.rounded_rectangle((guests_x, guests_y, guests_x + panel_width, guests_y + panel_height), radius=2, fill="#1a1f26")
draw.text((guests_x + 40, guests_y + 30), "Guests", font=f_subtitle, fill="white")

# Guests Tiles

columns = 4
gap = 24
tile_width = (panel_width - 80 - gap * (columns - 1)) // columns
tile_height = 120

max_guests = 20
shown_guests = guests[:max_guests]
hidden_guests = len(guests) - len(shown_guests)

for i, g in enumerate(shown_guests):
    column = i % columns
    row = i // columns

    tile_x = guests_x + 40 + column * (tile_width + gap)
    tile_y = guests_y + 130 + row * (tile_height + gap)

    up = g["status"] == "running"

    draw.rounded_rectangle((tile_x, tile_y, tile_x + tile_width, tile_y + tile_height), radius=2, fill="#202226")
    draw.ellipse((tile_x + 24, tile_y + 30, tile_x + 44, tile_y + 50), fill= "#7ec699" if up else "#4a5058")

    draw.text((tile_x + 60, tile_y + 20), g.get("name", "?"), font=f_label, fill="white" if up else "#7d8590")
    draw.text((tile_x + tile_width - 24, tile_y + 28), f"{g['vmid']} {g['type']}", font=f_tiny, fill="#7d8590", anchor="ra")

    if up:
        guest_cpu = g["cpu"] * 100
        guest_ram = g["mem"] / g["maxmem"] * 100
        stats = f"CPU {guest_cpu:.0f}%   RAM {guest_ram:.0f}%"
    else:
        stats = "stopped"

    draw.text((tile_x + 24, tile_y + 70), stats, font=f_label, fill="#7d8590")

# Storage Card

space = (height - 50) - (y + 120) - 60
max_storage = space // 90

storages = [s for s in storages if s.get("maxdisk")]
shown_storage = storages[:max_storage]
hidden_storage = len(storages) - len(shown_storage)

draw.rounded_rectangle((x, y, x + card_width, height - 50), radius=2, fill="#1a1f26")
draw.text((x + 40, y + 30), "Storage", font=f_subtitle, fill="white")

storage_y = y + 120
for s in shown_storage:
    used = s["disk"] / s["maxdisk"]
    label = f"{s['node']}/{s['storage']}"

    draw.text((x + 40, storage_y), label, font=f_label, fill="#7d8590")
    draw.text((x + card_width - 40, storage_y), f"{used * 100:.0f}%", font=f_label, fill="white", anchor="ra")

    draw.rounded_rectangle((x + 40, storage_y + 45, x + card_width - 40, storage_y + 60), radius=0, fill="#2a2f36")
    draw.rounded_rectangle((x + 40, storage_y + 45, x + 40 + (card_width - 80) * used, storage_y + 60), radius=0, fill=ram_usage_colour(used))

    storage_y += 90

if hidden_storage:
    draw.text((x + 40, storage_y), f"+{hidden_storage} more", font=f_label, fill="#7d8590")

img.save("wallpaper.png")