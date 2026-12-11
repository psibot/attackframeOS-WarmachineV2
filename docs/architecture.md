# Architecture

AttackFrameOS WarmachineV2 keeps the host a clean, stable Ubuntu LTS (via DragonOS
Resolute) and puts each foreign tool distribution in its own isolated box. Radio
tooling is the exception: it runs natively, because it needs direct USB, GPS and
low-latency access to hardware.

## Why containers for Kali and BlackArch?

Kali is Debian (`.deb` / apt) and BlackArch is Arch (`.pkg.tar.zst` / pacman). Their
packages cannot share one root filesystem without breaking each other's libraries,
and neither should be allowed to break the host. So AttackFrame does **not** install
Kali or BlackArch onto the host. Instead:

```mermaid
flowchart TB
    subgraph host["Host — DragonOS Resolute (Ubuntu 26.04 LTS) + GNOME"]
        native["Native radio layer\nSDR · SIGINT · wardriving\naf-sdr · af-wifi · af-wardrive …"]
        docker["Docker daemon"]
        shims["/usr/local/bin shims\n(from tools.tsv)"]
    end
    subgraph boxes["distrobox boxes (share host net, \$HOME, USB, display)"]
        kali["kali\nkali-rolling"]
        ba["blackarch\nArch + BlackArch"]
    end
    docker --> kali
    docker --> ba
    shims -. "kali <tool>" .-> kali
    shims -. "blackarch <tool>" .-> ba
```

Each box is a [distrobox](https://distrobox.it/) container on Docker that shares the
host's network, `$HOME`, USB devices and the display — so its tools behave like
native ones, raw sockets included. The boxes are created with `--cap-add=NET_ADMIN`,
`--cap-add=NET_RAW` and `--device=/dev/net/tun`, which is what lets scanners, packet
tools and VPN clients work from inside them.

## The four layers

### 1. Host — DragonOS Resolute + GNOME

The base root filesystem is unpacked from the DragonOS Resolute R2.2 live ISO
(Ubuntu 26.04 LTS). On top of it the build installs the GNOME desktop
(`packages/desktop.txt`), the live-boot and installer plumbing (`packages/base.txt`),
Docker and distrobox. DragonOS's own LXQt session stays installed as a fallback, but
GDM + GNOME becomes the default session. `snapd` is removed and Firefox comes from
Mozilla's apt repository instead of the Ubuntu snap.

### 2. Native radio layer (SDR / SIGINT / wardriving)

With `SIGINT=1` (the default) the build adds `packages/sigint.txt` plus the Warmachine
tools, icons and launchers. These run **natively** on the host. Packages come from the
Ubuntu archive, the **DragonOS PPA** (`alphafox02.github.io/resolute_ppa`) and the
**Kismet** repository. If DragonOS already built a binary from source, the apt package
for it is skipped so the source build is not shadowed.

See [SDR / SIGINT / wardriving](sigint.md) and [Supported hardware](hardware.md).

### 3. Kali layer (Debian / apt)

The `kali` box is built from `docker.io/kalilinux/kali-rolling` with a curated tool
set (`packages/kali-core.txt`) baked in. More is available on demand via Kali
metapackages. See [The Kali layer](kali.md).

### 4. BlackArch layer (Arch / pacman)

The `blackarch` box is Arch Linux with the BlackArch repository bootstrapped by the
official `strap.sh`, again with a curated core set (`packages/blackarch-core.txt`).
Its core list deliberately focuses on tools Kali does not ship (or ships older), so
the two layers complement each other. See [The BlackArch layer](blackarch.md).

## Tool shims and `tools.tsv`

`/usr/share/attackframe/tools.tsv` is the master tool registry. Each row records a
tool's id, category, **preferred layer** (`kali` or `blackarch`), launch mode
(`gui`/`cli`), the command, a display name and a description:

```text
# id   category  layer  mode  command  name     description
nmap    Recon     kali   cli   nmap     Nmap     Network mapper and port scanner
rustscan Recon    blackarch cli rustscan RustScan Fast port discovery feeding nmap
```

At build time (and whenever you run `attackframe-box sync`) each box is queried for
which of these tools it actually provides. For every tool found, a tiny shim is
written to `/usr/local/bin`:

```sh
#!/bin/sh
# attackframe-shim: kali
exec /usr/local/bin/attackframe-box kali run nmap "$@"
```

The shim writer **never clobbers a real file**, and a native host tool of the same
name always wins over a box shim. Resolution order for a tool is: its preferred layer,
then kali, then blackarch. This is why `nmap` on the host shell transparently runs the
Kali `nmap`, while `rustscan` runs the BlackArch one — and the GNOME app-grid
launchers point at the same shims.

## Offline, baked images

Unless you build `TOOLSET=minimal`, both box images are saved into the ISO at
`/usr/share/attackframe/images/{kali,blackarch}.tar`. The first time a box is created,
`attackframe-box` loads the baked image into Docker — no network needed. Only if no
baked image is present does it fall back to pulling `kali-rolling` / `archlinux` from
the internet.

!!! note "Docker storage on the live ISO"
    On the live ISO the root filesystem is an overlay over squashfs, and Docker's
    overlay storage cannot sit on top of another overlay. First boot therefore gives
    Docker a **tmpfs** (RAM) store — loading a multi-GB image briefly needs about
    twice its size in RAM. For a USB stick, label a spare partition `AF-DOCKER`
    (ext4/xfs/btrfs) and first boot uses it for persistent Docker storage instead.
    See [First boot & post-install](post-install.md).
