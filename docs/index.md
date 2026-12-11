# AttackFrameOS WarmachineV2

**The official AttackFrameOS deployment.** A cyberpunk penetration-testing distro:
a **DragonOS Resolute** base (Ubuntu 26.04 LTS + a full SDR stack) with a neon-HUD
**GNOME** desktop, a **native** SDR / SIGINT / wardriving layer, and two tool
arsenals that run side by side as **Docker** boxes — the full **Kali** repository
and the full **BlackArch** repository. All artwork is original.

```
 ▄▀█ ▀█▀ ▀█▀ ▄▀█ █▀▀ █▄▀ ▞▞ █▀▀ █▀█ ▄▀█ █▀▄▀█ █▀▀
 █▀█  █   █  █▀█ █▄▄ █ █ ▞▞ █▀  █▀▄ █▀█ █ ▀ █ ██▄
```

!!! warning "Authorised use only"
    AttackFrameOS WarmachineV2 bundles offensive security, radio and wardriving
    tooling. Use it **only** against systems, networks and signals you own or are
    explicitly authorised to test. Only capture, decode or transmit where you are
    licensed and permitted to; wardrive only where surveying is lawful, and treat
    the data you collect accordingly. You are responsible for staying within the
    law and the scope of your engagement.

## Why "WarmachineV2" is the official deployment

Earlier AttackFrame builds started from a plain debootstrapped Ubuntu and bolted a
desktop and tool layers on top. **WarmachineV2** makes the radio-first build the
default and promotes it to the canonical OS image:

- **A real SDR base, not an add-on.** The root filesystem is unpacked from the
  **DragonOS Resolute R2.2** live ISO, so the whole DragonOS source-built SDR stack
  (GNU Radio, SDR++, SDRangel, gqrx, FALCON, SatDump …) is present from the first
  boot. AttackFrame layers its GNOME desktop, branding and tooling over it.
- **One image, every layer.** Host radio tools run **natively** (they need USB
  radios, GPS and low latency), while Kali and BlackArch run as isolated Docker
  boxes. When a tool exists both natively and in a box, the native one wins.
- **Offline-ready.** The curated Kali and BlackArch images are baked into the ISO
  and loaded into Docker on first use, so the arsenals work with no network.
- **Installs to disk, Secure Boot capable.** `attackframe-install` writes a
  bootable UEFI+BIOS system, Secure Boot included, carrying the baked tool images.

The default build is `BASE=dragonos SIGINT=1 TOOLSET=core`. The older plain-Ubuntu
AttackFrame is still available (`BASE=ubuntu ./build.sh`) but is no longer the
headline deployment.

## The stack at a glance

| Layer | Source | Runs as | On the ISO |
| --- | --- | --- | --- |
| **Host** | DragonOS Resolute (Ubuntu 26.04 LTS) + GNOME | native, casper live boot | desktop, drivers, SDR stack, Docker, distrobox |
| **Radio** | Ubuntu archive + DragonOS PPA + Kismet repo | **native** on the host | SDR / SIGINT / wardriving tools, `af-*` commands |
| **Kali** | `kali-rolling` (every Kali metapackage reachable) | distrobox box `kali` on Docker | curated core image, baked in |
| **BlackArch** | Arch + BlackArch (~2,800 tools, 50+ groups) | distrobox box `blackarch` on Docker | curated core image, baked in |

Tools listed in `tools.tsv` get a shim in `/usr/local/bin`, so `nmap`, `sudo nmap`,
`burpsuite`, `katana` … work straight from the host shell and the GNOME app grid.
Anything else runs with `kali <cmd>` / `blackarch <cmd>`.

## Quick start

```bash
# build the ISO (Docker + the compose plugin required; ~100 GB free disk)
./build.sh                                   # BASE=dragonos SIGINT=1 TOOLSET=core

# boot out/attackframe-warmachine-<date>-amd64.iso, then install to disk:
sudo attackframe-install /dev/sda --user ghost

# on the running system — the tool arsenals (created on first use):
af-sdr                      # list connected SDRs / GPS / Wi-Fi / Bluetooth
kali nmap -sV target        # run a Kali tool
blackarch rustscan -a host  # run a BlackArch tool
attackframe-arsenal status  # state of both boxes
```

## Where to go next

- [Architecture](architecture.md) — the host, the two boxes, the native radio layer, and how they coexist.
- [Building the ISO](build.md) — `build.sh`, the containerised builder, and the build knobs.
- [Installing to disk](install.md) — `attackframe-install`, Secure Boot, the `docker` group.
- [The Kali layer](kali.md) — the `kali-rolling` image, metapackages, the curated core set.
- [The BlackArch layer](blackarch.md) — `strap.sh`, categories/groups, and what it adds over Kali.
- [SDR / SIGINT / wardriving](sigint.md) — the native radio layer and the `af-*` commands.
- [Supported hardware & drivers](hardware.md) — radios, Wi-Fi adapters and Hak5 gear.
- [Hardening & security posture](hardening.md) — what is locked down, and what is not.
