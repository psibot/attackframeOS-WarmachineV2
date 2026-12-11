# Building the ISO

The ISO is built inside a privileged Docker builder container, so the only hard
requirement on your host is Docker with the Compose plugin. The builder talks to your
host's Docker daemon (socket mount) to build the Kali and BlackArch layer images, so
they stay cached between builds.

## Requirements

- **Docker** + the Compose plugin (or `docker-compose` v1):
  ```bash
  sudo apt install docker.io docker-buildx docker-compose-v2
  ```
- About **100 GB free disk**: a ~4 GB base ISO, a ~15 GB DragonOS root, GNOME and the
  two tool images.
- A few GB of RAM and a good connection. Any Linux host works.

`build.sh` uses your Docker daemon directly if you are in the `docker` group;
otherwise it re-runs itself with `sudo`.

## The one-liner

```bash
./build.sh
```

That is the default **Warmachine** build: `BASE=dragonos SIGINT=1 TOOLSET=core`. It
downloads (and caches, resumably) the DragonOS Resolute R2.2 ISO, verifies its
checksum, unpacks its root filesystem, overlays GNOME + the AttackFrame desktop + the
radio layer, builds the curated Kali and BlackArch images, and wraps everything in a
hybrid BIOS/UEFI GRUB ISO.

Output: `out/attackframe-warmachine-<date>-amd64.iso` (plus a `.sha256`).

```bash
# reuse a DragonOS ISO you already downloaded (it must live inside the repo)
DRAGONOS_ISO=.cache/dragonos/DragonOS_Resolute_R2.2.iso ./build.sh

# the original plain-Ubuntu AttackFrame (debootstrap, no DragonOS)
BASE=ubuntu ./build.sh

# leave the radio layer out
SIGINT=0 ./build.sh
```

## Build variables

| Variable | Default | Meaning |
| --- | --- | --- |
| `BASE` | `dragonos` | `dragonos` = unpack the DragonOS Resolute ISO's root filesystem · `ubuntu` = debootstrap plain Ubuntu |
| `SIGINT` | `1` | install `packages/sigint.txt` + the Warmachine tools, icons and launchers |
| `TOOLSET` | `core` | `minimal` = no baked images (pulled on first use) · `core` = curated Kali + BlackArch images · `large` = `kali-linux-default` + the BlackArch groups in `BA_GROUPS` |
| `UBUNTU_SUITE` | `resolute` | target suite: `resolute` (26.04) or `noble` (24.04) for the older DragonOS Noble base |
| `DRAGONOS_URL` | SourceForge `DragonOS_Resolute_R2.2.iso` | where to download the base ISO (cached in `.cache/dragonos/`, resumable) |
| `DRAGONOS_ISO` | — | use a local ISO instead (must be inside this repo, e.g. under `.cache/dragonos/`) |
| `DRAGONOS_SHA256` | published `.sha256` | expected checksum; the build stops on a mismatch |
| `KALI_IMAGE` | `docker.io/kalilinux/kali-rolling:latest` | base image for the Kali layer |
| `BLACKARCH_BASE` | `docker.io/archlinux/archlinux:latest` | base image for the BlackArch layer |
| `KALI_META` | — | extra Kali metapackage baked into the Kali image |
| `BA_GROUPS` | `recon webapp exploitation cracker wireless` | BlackArch groups used by `TOOLSET=large` |
| `STRAP_SHA1` | — | enforce the BlackArch `strap.sh` checksum (published on blackarch.org/downloads) |
| `SQUASHFS_LEVEL` | `15` | zstd compression level for the root filesystem |
| `KERNEL_PKG` | auto | kernel metapackage (auto-chosen when the base has no kernel) |

## How the build runs

`build.sh` validates the arguments, checks it can reach the Docker daemon, then runs:

```bash
docker compose -f docker-compose.yml run --rm builder
```

The builder (`docker-compose.yml`) is a privileged `ubuntu:24.04` container — pinned
and decoupled from the target suite, because the DragonOS base comes from its ISO, not
from this image. It mounts the repo at `/af`, a work dir at `/work`, and the host
Docker socket, then runs `scripts/build-in-container.sh`, which:

1. **Root filesystem.** `BASE=dragonos` downloads + checksums the DragonOS ISO and
   unsquashes its casper layers into the rootfs; `BASE=ubuntu` debootstraps Ubuntu.
2. **Base + desktop.** Configures apt sources, pins out `snapd`, adds Mozilla's
   Firefox repo, removes DragonOS's snapd, installs the kernel (if needed), the base
   system and GNOME, and makes GDM + GNOME the default session.
3. **Radio layer** (`SIGINT=1`). Adds the DragonOS PPA + Kismet repo, resolves and
   installs `packages/sigint.txt` (skipping anything the DragonOS base already builds
   from source), installs RfCat from PyPI, and builds the morrownr Realtek Wi-Fi DKMS
   drivers for the ISO kernel.
4. **Overlay + branding.** Copies `profile/airootfs` over the rootfs, renders the
   artwork and wallpapers, and sets the AttackFrame identity (os-release, plymouth,
   `/etc/issue`).
5. **Tool layers.** Builds the Kali and BlackArch images on the host Docker daemon,
   indexes which `tools.tsv` binaries each provides, and saves the images into the
   rootfs (unless `TOOLSET=minimal`).
6. **Secure Boot.** Fetches Ubuntu's signed shim + GRUB so the ISO and the installed
   system boot with Secure Boot on (falls back to an unsigned standalone GRUB if they
   are unavailable).
7. **Pack.** Squashes the rootfs (zstd) and builds a hybrid BIOS/UEFI GRUB ISO with
   live, copy-to-RAM, persistent and safe-graphics boot entries.

Package names that have vanished from a repo are skipped with a warning; inside the
box images they are logged to `/var/log/attackframe-skipped.txt` (and failures to
`/var/log/attackframe-failed.txt`).

!!! tip "Caches and work files"
    Download caches live in `.cache/` and build scratch in `.work/` — both are
    git-ignored. The ISO and its checksum land in `out/`, also git-ignored. Deleting
    `.cache/dragonos/*.iso` forces a fresh base download.

## Test the ISO in a VM

```bash
qemu-system-x86_64 -enable-kvm -m 8G -smp 4 \
  -cdrom out/attackframe-warmachine-*.iso -vga virtio -display gtk,gl=on
# UEFI: add  -bios /usr/share/ovmf/OVMF.fd
```

Give the VM plenty of RAM — on the live ISO Docker's image store is in RAM, and
loading a multi-GB tool image briefly needs about twice its size.
