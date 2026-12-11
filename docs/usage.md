# Usage & examples

A tour of day-to-day life on AttackFrameOS WarmachineV2, pulling the layers together.

!!! warning "Authorised use only"
    Every example below is for systems, networks and signals you own or are
    explicitly authorised to test, and for transmitting only where you are licensed.

## The desktop

GDM logs you into the AttackFrame GNOME session (DragonOS's LXQt stays available as a
fallback at the login screen). The app grid is organised into AttackFrame folders —
the offensive tools (from `tools.tsv`, shimmed from the Kali/BlackArch boxes) and, with
the radio layer, the SDR / Wardrive / SIGINT / Ham+Sat / Devices folders. Launching a
GUI tool from the grid runs it out of its box onto your desktop; a CLI tool opens in
the AttackFrame terminal with its help, then a shell.

## Offensive tooling

Shimmed tools just work from any shell:

```bash
nmap -sV -sC 10.0.0.0/24         # Kali nmap, transparently
rustscan -a 10.0.0.5 -- -sV      # BlackArch rustscan → nmap
ffuf -u https://host/FUZZ -w /usr/share/seclists/...   # paths resolve in your real $HOME
sudo bettercap -iface wlan1      # raw sockets work inside the box
```

Anything not shimmed runs via its box:

```bash
kali msfconsole                  # Metasploit from the Kali box
kali                             # a Kali shell
blackarch sliver                 # Sliver C2 from the BlackArch box
blackarch                        # a BlackArch shell
```

Manage and extend the arsenals:

```bash
attackframe-arsenal status       # box state
attackframe-arsenal search nuclei   # search both layers
attackframe-arsenal install kali:tools-wireless ba:webapp
attackframe-arsenal update       # host + both boxes
attackframe-arsenal menu         # interactive menu
```

See [Using the tool layers](tool-layers.md), [Kali](kali.md), [BlackArch](blackarch.md).

## Radio & wardriving

```bash
af-sdr                           # what radios / GPS / Wi-Fi / Bluetooth are connected
af-sdr test                      # self-test each radio
af-sdr sweep 400:470             # wideband survey → ~/sigint/sweeps/*.csv

af-wifi                          # ALFA chipset + driver + monitor-mode status
af-wifi mon wlan1                # put an adapter into monitor mode

af-gps                           # point gpsd at a USB GPS, show cgps

# a wardriving session with GPS (Wi-Fi radios auto-picked, never your uplink)
af-wardrive start -i wlan1 -b -r -a -n downtown
af-wardrive status               # live device count + GPS fix
af-wardrive ui                   # Kismet web UI (localhost, pre-seeded login)
af-wardrive stop                 # stop + export WiGLE CSV, KML, pcapng
af-wardrive export all --upload  # re-export everything; upload CSVs to WiGLE
```

Field devices:

```bash
af-flipper                       # Flipper Zero (qFlipper / serial CLI / screenshot)
af-ducky run payload.txt         # encode DuckyScript → inject.bin onto the SD card
af-bunny                         # connect to a Hak5 Bash Bunny (ssh root@172.16.64.1)
af-pineapple                     # set up a WiFi Pineapple and open its UI
```

See [SDR / SIGINT / wardriving](sigint.md) and [Supported hardware](hardware.md).

## Keeping it current

```bash
attackframe-arsenal update       # apt full-upgrade on the host + update both boxes + resync shims
attackframe-box sync             # just re-index the boxes and rewrite shims + launchers
```

On a disk-installed system, kernel updates rebuild the out-of-kernel Wi-Fi drivers via
DKMS autoinstall; `af-wifi install-drivers` rebuilds them on demand for the running
kernel.

## Common gotchas

!!! tip "A box's first use is slow"
    The first `kali`/`blackarch` invocation loads a multi-GB baked image into Docker
    and initialises the container — about a minute. Later invocations are instant.

!!! tip "Live USB running out of RAM"
    On the live ISO Docker's store is in RAM. If image loads fail for lack of memory,
    give the machine more RAM or add an `AF-DOCKER` partition — see
    [First boot & post-install](post-install.md).

!!! tip "A tool exists in both a box and natively"
    The native host tool always wins the shim, and the radio stack runs natively. Use
    `kali <tool>` / `blackarch <tool>` to force a specific box's copy.
