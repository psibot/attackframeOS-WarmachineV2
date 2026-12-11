# Hardening & security posture

AttackFrameOS WarmachineV2 is a penetration-testing workstation, not a hardened
server. Its priorities are capable tooling and frictionless access to hardware and
containers. This page is an honest account of what is locked down, what is deliberately
loosened, and what is **not** done so you can decide what to add for your threat model.

!!! warning "Authorised use only"
    This OS exists to test systems you own or are authorised to test. The posture
    below assumes an operator-owned machine used for sanctioned work.

## What is locked down

- **No snaps.** `snapd` is purged from the DragonOS base and pinned out
  (`/etc/apt/preferences.d/attackframe-no-snap`, priority `-10`). Firefox comes from
  Mozilla's apt repository (pinned, `/etc/apt/preferences.d/attackframe-mozilla`)
  rather than the Ubuntu snap, so there's no snap confinement layer and no snap store.
- **Secure Boot capable.** When Ubuntu's signed shim + GRUB are available, both the
  ISO and the installed system boot with Secure Boot **on**: Microsoft-signed shim →
  Canonical-signed GRUB → Ubuntu's signed kernel. See [Installing to disk](install.md#secure-boot).
- **Base image integrity.** The DragonOS base ISO is checksum-verified during the
  build (fatal on mismatch when a checksum is known). The BlackArch `strap.sh` can be
  pinned with `STRAP_SHA1` to make a mismatch fatal.
- **Kismet is localhost-only.** The web UI binds to localhost
  (`/etc/kismet/kismet_site.conf`); its login is pre-seeded per machine in
  `~/.config/attackframe/kismet-web.txt`.
- **Tool arsenals are isolated.** Kali (`.deb`) and BlackArch (`.pkg.tar.zst`) never
  touch the host filesystem — each lives in its own Docker/distrobox container, so a
  broken or hostile package in one can't corrupt the host or the other box.
- **ModemManager kept off serial gear.** udev rules keep ModemManager away from the
  Flipper Zero, Bash Bunny and YARD Stick One CDC-ACM/serial ports so it can't
  interfere with (or send AT commands to) them.
- **Firmware updates rebuild drivers safely.** DKMS autoinstall is restored after the
  build so kernel updates rebuild the out-of-kernel Wi-Fi drivers.

## What is deliberately loosened

These are conscious trade-offs for a pentest box. Know them, and tighten them if your
situation calls for it.

!!! danger "`docker` group membership is root-equivalent"
    The operator is in the `docker` group so the Kali/BlackArch boxes and app-grid
    launchers run with no password prompt. Anyone in `docker` can gain root on the host
    via the Docker socket. Install with `attackframe-install --no-docker-group` to
    leave it out — the boxes then run through `sudo` instead.

- **Passwordless sudo on the live ISO.** The live `ghost` operator has passwordless
  sudo (a live-session convenience). An **installed** system uses normal
  password-prompted sudo.
- **Autologin on the live ISO.** The live session auto-logs in as `ghost` with no
  password. Treat a running live session as an unlocked root-capable shell.
- **Containers run with raised capabilities.** Both boxes are created with
  `--cap-add=NET_ADMIN`, `--cap-add=NET_RAW` and `--device=/dev/net/tun`, and share
  the host network, `$HOME`, USB and display. That's what makes scanners, packet tools
  and VPN clients work like native ones — but it also means a box has broad access to
  your host network and home directory. Don't run untrusted code in them.
- **Broad hardware access.** The operator is in `plugdev`, `dialout`, `bluetooth`,
  `wireshark` and `kismet`, and Kismet/Wireshark capture helpers are setuid for the
  `kismet`/`wireshark` groups. This is required for radios, GPS and packet capture
  without `sudo`.

## What is NOT done (add it yourself if you need it)

The build does not configure any of the following — they are left to the operator:

- **No host firewall by default.** No `ufw`/`nftables` ruleset is shipped or enabled.
  (OpenVPN and WireGuard clients are installed, but no VPN is configured.)
- **No full-disk encryption.** `attackframe-install` creates a plain ext4 root — there
  is no LUKS/encryption step. If you need an encrypted disk, provision it yourself
  (e.g. via the Arch `archinstall` + `attackframe-postinstall` path with LUKS, or set
  up encryption before copying the system).
- **No automatic security updates / unattended-upgrades.** Update with
  `attackframe-arsenal update` (host + both boxes) on your own cadence.
- **No MAC framework policy tuning**, auditd, or CIS-style lockdown. This is a rolling
  tool platform, not a compliance baseline.

## Operator checklist

- Install to disk and set a strong password; don't leave a live session unattended.
- Decide on `--no-docker-group` based on who else uses the machine.
- Add a firewall and, if the data warrants it, disk encryption.
- Keep `STRAP_SHA1` pinned for reproducible, verified BlackArch builds.
- Review `/var/log/attackframe-skipped.txt` / `attackframe-failed.txt` in the boxes to
  know what did and didn't install.
