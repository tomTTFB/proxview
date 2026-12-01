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
running = [g for g in guests if g["status"] == "running"]

draw = ImageDraw.Draw(img)

f_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 80)
f_subtitle = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 60)
f_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 45)
f_label = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 35)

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

for n in nodes:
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

img.save("wallpaper.png")