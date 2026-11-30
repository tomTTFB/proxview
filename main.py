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

resources = proxmox.cluster.resources.get()
img = Image.new("RGB", (width, height), "#111418")

nodes = [r for r in resources if r["type"] == "node"]
guests = [r for r in resources if r["type"] in ("qemu", "lxc")]
running = [g for g in guests if g["status"] == "running"]

draw = ImageDraw.Draw(img)

f_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 80)
f_subtitle = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 60)
f_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 45)

# title
draw.text((50, 50), "Proxview", font=f_title, fill="white")

# subtitle
summary = f"{name}  ·  {len(nodes)} nodes  ·  {len(running)}/{len(guests)} guests running"
draw.text((50, 150), summary, font=f_small, fill="#7d8590")

# time
now = datetime.now().strftime("%H:%M")
draw.text((width - 50, 50), now, font=f_title, fill="white", anchor="ra")

img.save("wallpaper.png")