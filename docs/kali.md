# The Kali layer

Kali is Debian-based (`.deb` / apt). On AttackFrameOS it runs as the distrobox box
**`kali`** on Docker, built from the official `kalilinux/kali-rolling` image. It is
never installed on the host.

!!! warning "Authorised use only"
    The Kali arsenal is offensive tooling. Use it only against systems you own or are
    explicitly authorised to test.

## Repository & keyring

There is no manual key handling on AttackFrame's side: the box starts from the
upstream **`docker.io/kalilinux/kali-rolling:latest`** image, which already carries
the `kali-archive-keyring` and the `kali-rolling` apt sources. Package installs are
plain `apt-get` against the Kali mirror network.

Override the base image if you need to:

```bash
AF_KALI_IMAGE=docker.io/kalilinux/kali-rolling:latest attackframe-kali setup
```

## How the image is built

`containers/kali/Containerfile` (built by `scripts/build-in-container.sh`):

1. `FROM kalilinux/kali-rolling`, then `apt-get update` + `full-upgrade`.
2. Installs **distrobox's own dependencies** (sudo, bash, curl, locales, the VTE/GL
   libraries, CA certificates, …) so the first `distrobox enter` needs no network.
3. Installs the curated tool set from `packages/kali-core.txt`, optionally plus a Kali
   metapackage (`META`, e.g. `kali-linux-default` with `TOOLSET=large`).

The install is resilient: any name with **no install candidate** in Kali (dropped, or
only referenced by other packages) is skipped and logged to
`/var/log/attackframe-skipped.txt` in the image. If a batch install still fails, it
retries package-by-package so one bad package can't break the whole image; failures go
to `/var/log/attackframe-failed.txt`.

## The curated core set

`packages/kali-core.txt` is what's baked into the image. It is organised by category:

| Category | Tools |
| --- | --- |
| **Recon** | nmap, masscan, amass, subfinder, dnsenum, dnsrecon, whatweb, theharvester, enum4linux-ng, smbmap, netdiscover, arp-scan |
| **Web** | burpsuite, zaproxy, sqlmap, nikto, gobuster, ffuf, feroxbuster, wfuzz, wpscan, nuclei, httpx-toolkit |
| **Exploit** | metasploit-framework, exploitdb, python3-pwntools |
| **Crack** | john, hashcat, hydra, medusa, crunch, cewl, hashid, seclists, wordlists |
| **Wireless** | aircrack-ng, kismet, reaver, wifite, hcxtools, hcxdumptool |
| **Sniff / spoof** | wireshark, tcpdump, ettercap-graphical, bettercap, responder, mitmproxy |
| **Active Directory** | python3-impacket, impacket-scripts, netexec, evil-winrm, bloodhound, bloodhound.py, kerbrute, certipy-ad |
| **Reverse** | ghidra, radare2, gdb, binwalk, jadx, apktool |
| **Forensics** | volatility3, sleuthkit, foremost, libimage-exiftool-perl, testdisk |
| **Pivot / util** | proxychains4, tor, openvpn, wireguard-tools, socat, netcat-openbsd, chisel, ligolo-ng |

The baked copy of this list is kept on the system at
`/usr/share/attackframe/kali-core.txt`.

## Installing more — `setup` targets

`attackframe-kali setup [target...]` maps targets to Kali package names:

| Target | Resolves to |
| --- | --- |
| `core` *(default)* | the curated `kali-core.txt` set |
| `default` / `large` / `everything` / `headless` / `firmware` / `arm` / `nethunter` | `kali-linux-<target>` |
| `top10` | `kali-tools-top10` |
| `tools-<name>` | `kali-<tools-name>` (e.g. `tools-wireless` → `kali-tools-wireless`) |
| `kali-*` | passed through verbatim |
| any other name | treated as a raw apt package |

```bash
attackframe-kali setup default            # the standard Kali desktop tool set
attackframe-kali setup top10              # the Kali "top 10"
attackframe-kali setup tools-web tools-wireless
attackframe-kali setup everything         # 15+ GB — warned before it starts
attackframe-kali install seclists         # a single apt package
attackframe-kali search gobuster          # apt-cache search inside the box
```

List the available metapackages with `attackframe-arsenal kali-metas`.

!!! tip "`everything` is large"
    `kali-linux-everything` is 15+ GB. On the live ISO that lands in RAM/the
    `AF-DOCKER` partition; install it on a disk-installed system.

## Running Kali tools

```bash
kali nmap -sV 10.0.0.0/24        # run a tool directly
kali                             # open a Kali shell
nmap -sV target                  # shimmed: runs in the Kali box transparently
sudo nmap -sS target             # raw sockets work (NET_RAW/NET_ADMIN on the box)
attackframe-kali enter           # interactive shell (same as `kali`)
attackframe-kali update          # apt update && full-upgrade && autoremove in the box
```

Because the box shares the host network, `$HOME`, USB and display, tools read and
write your real files, reach the real network, and GUI tools (Burp, ZAP, Wireshark,
Ghidra) open on your desktop.

## How Kali coexists with BlackArch and the host

- Kali lives entirely inside its container; its `.deb` packages never touch the
  Ubuntu host or the BlackArch box.
- `tools.tsv` makes Kali the **preferred** layer for most mainstream tools, so their
  shims point at the Kali box.
- When a tool exists natively on the host (e.g. the SDR/wardriving stack) the native
  one wins and no Kali shim is written.
- Delete and rebuild freely: `attackframe-kali remove` deletes the box but keeps the
  baked image, so `setup` re-creates it offline.

See [Using the tool layers](tool-layers.md) for the cross-layer front-end and
[The BlackArch layer](blackarch.md) for its counterpart.
