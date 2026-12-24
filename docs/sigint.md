# SDR / SIGINT / wardriving

This is the Warmachine radio layer — the reason WarmachineV2 starts from DragonOS
Resolute. Unlike the Kali and BlackArch arsenals, these tools run **natively** on the
host, because they need direct USB access to radios, serial GPS, low latency and
packet capture. When a tool exists both natively and in a box, the native one wins.

!!! warning "Licensed & lawful use only"
    Only capture, decode or **transmit** where you are licensed and permitted to.
    Wardrive only where surveying is lawful, and treat the data you collect
    accordingly. Many of these tools can transmit — know your local rules before you
    key up.

## Where the tools come from

With `SIGINT=1` (the default) the build installs `packages/sigint.txt` from three
sources:

- the **Ubuntu archive** for the target suite (resolute / 26.04);
- the **DragonOS PPA** (`alphafox02.github.io/resolute_ppa`) — SDR++, SDRangel, gqrx,
  FALCON, JTDX, QLog, SDRconnect and more;
- the **Kismet** repository (per-codename; falls back to the noble repo if the suite's
  repo isn't up yet).

Because the DragonOS base already builds much of its SDR stack from source into
`/usr/local`, each `sigint.txt` line can name a binary; if the base already provides
it, the apt package is skipped so the source build is not shadowed. RfCat (for the
YARD Stick One) is installed from PyPI, since it isn't packaged for Ubuntu.

Launchers appear only for what is actually installed, driven by
`/usr/share/attackframe/sigint.tsv`. DragonOS's own duplicate menu entries are hidden
in GNOME only (LXQt keeps them), and the icon themes also cover the upstream icon
names so stock launchers match the look.

## Tool groups

| Group | Tools |
| --- | --- |
| **SDR** | Gqrx, SDR++, SDRangel, CubicSDR, GNU Radio Companion, Inspectrum, URH, CyberEther, SDRconnect, SDRReceiver, HackRF tools, bladeRF, Signal SDR Pro, Spectrum Sweep, SoapySDR probe, SDR Doctor |
| **Wardrive** | Wardrive, Wi-Fi Adapters, WiFi Pineapple, Kismet Web UI, GPS Status, WiGLE Export, Airodump-ng, Wavemon, horst, hcxdumptool, Ubertooth, BTScanner, GpsPrune, Viking |
| **SIGINT** | rtl_433, dump1090, multimon-ng, Dire Wolf, gr-gsm, FALCON, LTE Cell Scanner, SDRTrunk, DSD-FME, Kalibrate, AIS-catcher, welle.io, RfCat (YARD Stick One) |
| **Ham + Sat** | SatDump, Gpredict, GNSS-SDR, WSJT-X, JTDX, JS8Call, Fldigi, QSSTV, QLog, CHIRP, Xastir, FreeDV |
| **Devices** | qFlipper, Flipper CLI, USB Rubber Ducky encoder, Hak5 Bash Bunny |

## The `af-*` radio commands

| Command | What it does |
| --- | --- |
| `af-sdr` | list connected SDRs / GPS / Wi-Fi (monitor-capable?) / Bluetooth, with driver + group checks |
| `af-sdr test` | per-radio self-test: `rtl_test`, `hackrf_info`, `bladeRF-cli`, `uhd_find_devices`, `iio_info`, `LimeUtil`, `SoapySDRUtil`, `ubertooth-util`, YARD Stick One |
| `af-sdr fix` | blacklist the DVB-T driver that grabs RTL-SDR sticks, build the ALFA ACH driver, reload udev, add you to `plugdev`/`dialout`/`wireshark`/`kismet` |
| `af-sdr sweep 400:470` | wideband survey to `~/sigint/sweeps/*.csv` (`hackrf_sweep`, else `rtl_power`) |
| `af-sdr bladerf` | bladeRF firmware / FPGA bitstream status, and how to flash them |
| `af-sdr signalsdr` | Signal SDR Pro: probe its ADALM-Pluto (libiio) and USRP B210 (UHD) compatibility modes |
| `af-wifi` | ALFA adapters: chipset + driver status, monitor mode (`af-wifi mon wlan1`), MAC randomise, `fix-axml` BT workaround |
| `af-wifi install-drivers` | build the out-of-kernel Realtek DKMS drivers (RTL8814AU / 8821CU / 8812BU) from morrownr for the running kernel |
| `af-pineapple` | Hak5 WiFi Pineapple (all versions): find the USB-Ethernet NIC, configure it, open the UI, `share` your uplink to it |
| `af-flipper` | Flipper Zero: `qFlipper`, `af-flipper cli` (serial shell), `af-flipper cmd "device_info"`, `af-flipper screenshot` |
| `af-ducky` | USB Rubber Ducky: `af-ducky run payload.txt` encodes DuckyScript → `inject.bin` and copies it to the SD card; `af-ducky new` for a starter |
| `af-bunny` | Hak5 Bash Bunny: connect (host net + `ssh root@172.16.64.1`), `af-bunny share`, `af-bunny deploy <dir> switch1`, `af-bunny payloads`/`new` |
| `af-gps` | point gpsd at a USB GPS and show `cgps`; `af-gps fix` prints a one-line position |
| `af-wardrive start [-i wlan1] [-b] [-r] [-a] [-n name]` | Kismet session with GPS in `~/Documents/AttackFrame/wardrive/<date>`, never inside a git repo. Wi-Fi radios are picked automatically, never your uplink. Optional Bluetooth, rtl_433 and ADS-B sources |
| `af-wardrive stop` | stop Kismet and export **WiGLE CSV** (`.csv.gz`), **KML** and pcapng |
| `af-wardrive status` / `ui` | live device count + GPS fix / open the Kismet web UI (login pre-seeded in `~/.config/attackframe/kismet-web.txt`) |
| `af-wardrive export all --upload` | re-export every session; `--upload` sends the CSVs to your WiGLE account (`WIGLE_API_NAME`, `WIGLE_API_TOKEN`) |

## Wardriving notes

- Kismet's web UI listens on **localhost only** (`/etc/kismet/kismet_site.conf`).
- gpsd picks up USB receivers on hotplug (`/etc/default/gpsd`).
- The live operator `ghost` is added to `plugdev`, `dialout`, `bluetooth`, `wireshark`
  and `kismet` at boot, so radios, serial GPS, packet capture and Kismet work without
  `sudo`.
- `af-wardrive` always leaves your uplink NIC alone and picks Wi-Fi capture radios
  automatically.

For the radios and adapters these commands drive, see
[Supported hardware & drivers](hardware.md).
