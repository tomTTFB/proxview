# Proxview

A live desktop wallpaper made in Python that shows the state of your Proxmox cluster.

## If you don't have a Proxmox cluster but would like to test

Use this as your PVE_HOST with no auth set

http://proxviewdemo.tomttfb.com/

## Description

Proxview is a Python script that pulls data from your Proxmox servers API and makes a wallpaper from it then sets it on your desktop and refreshes it every minute, It shows:

- **Nodes**: status, uptime, and CPU and RAM usage bars
- **Guests**: every VM and container with its ID, type, running/stopped status, and CPU and RAM usage
- **Storage**: how full each storage is
- **Shortcuts**: an empty area to put your desktop icons

Bars and numbers change from green to amber to red as the usage goes up. Stopped guests are greyed out and sorted to the front, so they never get hidden.

The layout scales to your screen's aspect ratio, and anything that doesn't fit (extra nodes, guests or storage) is summarised as "+(number) more" instead of going off the edge.

### Screenshots

![Proxview wallpaper](images/demo.png)

## Getting Started

### Dependencies

- Python 3.10 or newer
- A Proxmox cluster (tested on 8.4)
- A supported desktop:

| Desktop | Status |
| --- | --- |
| KDE Plasma (Linux) | Tested |
| GNOME (Linux) | Untested |
| Windows | Untested |
| macOS | Untested |

### Installing

1. Clone the repo and set up a virtual environment:

```bash
git clone https://github.com/tomTTFB/proxview.git
cd proxview
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Create a read-only API token in Proxmox:
   - Datacenter → Permissions → API Tokens → **Add**
   - Pick a user, give the token an ID (e.g. `proxview`), leave **Privilege Separation** ticked, and copy the secret (it is only shown once)
   - Datacenter → Permissions → **Add** → API Token Permission, with path `/`, your token, role **PVEAuditor**, and **Propagate** ticked

   PVEAuditor is read-only, so the token can see your cluster but can't change anything.

3. Copy the example config and fill it in:

```bash
cp .env.example .env
```

| Setting | What it is |
| --- | --- |
| `PVE_HOST` | IP or hostname of any node in the cluster |
| `PVE_USER` | The token's user, including the realm, e.g. `api@pam` |
| `PVE_TOKEN_NAME` | Just the token ID, e.g. `proxview` |
| `PVE_TOKEN_VALUE` | The token secret |
| `WIDTH` / `HEIGHT` | Your screen resolution |
| `NAME` | Name shown in the subtitle, e.g. `Homelab` |
| `REFRESH` | Seconds between updates (default 60) |

### Executing program

Run it with the venv active:

```bash
python main.py
```

The wallpaper updates straight away and then every `REFRESH` seconds.

## Help

**`401 Unauthorized: no such user`**
`PVE_USER` and `PVE_TOKEN_NAME` could be mixed up. The user needs the realm (`api@pam`), and the token name is only the ID (`proxview`), not `api@pam!proxview`.

**`401 Unauthorized: invalid token value`**
The secret is wrong. Remake your token

**Only nodes show up, no guests or storage**
The token's permission is missing or propagate wasn't ticked. Make sure it has PVEAuditor on `/` with Propagate ticked.

## License

This project is licensed under the MIT License. See the LICENSE file for details.
