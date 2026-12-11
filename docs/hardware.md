# Supported hardware & drivers

Drivers, firmware and udev rules ship **in the image** — plug the device in and it
works, with no per-device setup. Non-root access is through the `plugdev` group (the
live user is added at boot), and stable `/dev` symlinks are created
(`/dev/hackrf-one`, `/dev/bladerf`, `/dev/yardstickone`, …). The rules live in
`profile/airootfs/etc/udev/rules.d/90-attackframe-hardware.rules` (validated with
`udevadm verify`).

!!! warning "Authorised & licensed use only"
    These devices can receive, and several can transmit. Operate them only where you
    are licensed and permitted to.

## Software-defined radios

| Device | How it's supported |
| --- | --- |
| **RTL-SDR** (RTL2832U) | `rtl-sdr` + SoapySDR; the DVB-T TV driver is blacklisted (`/etc/modprobe.d/attackframe-rtlsdr.conf`) so the stick is free for SDR |
| **HackRF One** / **HackRF Pro** | `hackrf` host tools + libhackrf; the Pro is backward-compatible and uses the same tools and workflow as the One |
| **bladeRF** (x40/x115, 2.0 micro xA4/xA5/xA9) | `bladerf` + libbladeRF, with the **FX3 firmware and all FPGA bitstreams** baked in (`/usr/share/Nuand/bladeRF`); `af-sdr bladerf` shows and flashes them |
| **Signal SDR Pro** (signalens, AD9361) | runs in its two compatibility modes — **ADALM-Pluto** via `libiio`/`libad9361`, and **USRP B210** via `uhd-host` — so GQRX, GNU Radio and SDR++ reach it. `af-sdr signalsdr` probes both |
| Also covered | Airspy, LimeSDR, Ettus USRP B2xx, ADALM-Pluto, FUNcube. HackRF add-ons (Opera Cake, PortaPack) work through the HackRF tools as usual |

## ALFA USB Wi-Fi — the whole line-up

Every current ALFA adapter is recognised and gets the right driver (`af-wifi` names
the chipset + driver per device).

- **In-kernel, firmware only:** AR9271 (AWUS036NHA, Tube-UNA), RT3070/3572
  (AWUS036NH/NEH, AWUS051/052), RTL8187L (AWUS036H/EW), RTL8188EUS (AWUS036NHV),
  RTL8188RU (AWUS036NHR), MT7610U (AWUS036ACHM), MT7612U (AWUS036ACM), MT7921AU
  (AWUS036AXM/AXML/EAXM), CYW4373E (AWUS4374).
- **DKMS:** RTL8811AU/8812AU/8821AU (AWUS036AC/ACH/ACS/EAC, Tube-UAC) via
  `rtl8812au-dkms`; RTL8814AU (AWUS1900), RTL8821CU (AWUS036EACS) and RTL8812BU
  (AWUS036ACU) built from **morrownr's** repos (`af-wifi install-drivers`, baked into
  the image at build for the ISO kernel).
- **Tube-U4G LTE** sticks get `usb-modeswitch`.
- **AWUS036AXML quirk:** `af-wifi fix-axml` works around the MT7921AU
  Bluetooth-vs-Wi-Fi init bug on kernels that hit it.

!!! note "Why morrownr, not Ubuntu's `rtl8812au-dkms`"
    Ubuntu's packaged `rtl8812au-dkms` is the dead 2014 driver and won't build on
    current kernels. The build uses morrownr's maintained sources instead, built for
    the ISO kernel. On an installed system, `af-wifi install-drivers` builds them for
    your running kernel, and DKMS autoinstall rebuilds them on kernel updates.
    Monitor/injection defaults are set in `/etc/modprobe.d/attackframe-wifi.conf`.

## Hak5 & other field devices

| Device | How it's supported |
| --- | --- |
| **WiFi Pineapple** (Mark IV–VII, Nano, Tetra, Enterprise) | recognised as a USB-Ethernet gadget; `af-pineapple` sets up host networking, optional internet sharing, and opens the web UI |
| **Flipper Zero** | `qFlipper` + udev rules (serial `0483:5740`, DFU `0483:df11`); `af-flipper` gives a serial CLI, one-shot commands and a USB screen capture. ModemManager is kept off its port |
| **USB Rubber Ducky** (classic + 2022) | `af-ducky` compiles DuckyScript to `inject.bin` and deploys it to the microSD, using the Hak5 `duckencoder.jar` or a built-in DuckyScript 1.0 encoder, so it works offline. DuckyScript 3.0 control-flow still needs Hak5 Payload Studio |
| **Bash Bunny** (Mark I/II) | in arming mode it's a USB-Ethernet gadget + serial console + mass-storage udisk at `root@172.16.64.1`; `af-bunny` sets up host networking, SSH and optional internet sharing, and deploys payloads to the udisk (`switch1`/`switch2`). udev rule for the default `f000:1234` arming gadget keeps ModemManager off its serial port. Payloads come from the Hak5 [`bashbunny-payloads`](https://github.com/hak5/bashbunny-payloads) library |
| **Ubertooth One** | `ubertooth` tools + udev; Bluetooth/BLE sniffing (also a Kismet capture source) |
| **YARD Stick One** | **RfCat** (installed from PyPI — not in Ubuntu) + udev; ModemManager is kept off the CDC-ACM port. `rfcat -r` or the RFCAT launcher |

!!! info "duckencoder.jar"
    The legacy Hak5 `duckencoder.jar` is no longer hosted (the `hak5darren` repo was
    retired), so the build does not fetch it. `af-ducky` ships a built-in DuckyScript
    1.0 encoder and also uses ducktoolkit. Drop a jar at
    `/usr/share/attackframe/duckencoder.jar` (or set `AF_DUCKENCODER_JAR`) to get the
    extra keyboard layouts.

## Checking your hardware

```bash
af-sdr          # what's connected, with driver + group checks
af-sdr test     # per-radio self-tests
af-sdr fix      # unblacklist RTL-SDR, build ALFA ACH, reload udev, fix groups
af-wifi         # ALFA chipset + driver + monitor-mode status
```
