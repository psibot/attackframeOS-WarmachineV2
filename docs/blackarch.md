# The BlackArch layer

BlackArch is an Arch Linux overlay (`.pkg.tar.zst` / pacman) with ~2,800 tools in 50+
groups. On AttackFrameOS it runs as the distrobox box **`blackarch`** on Docker,
built from the official `archlinux/archlinux` image with the BlackArch repository
bootstrapped by the upstream `strap.sh`. It is never installed on the host.

!!! warning "Authorised use only"
    The BlackArch arsenal is offensive tooling. Use it only against systems you own or
    are explicitly authorised to test.

## Repository & keyring — the `strap.sh` bootstrap

BlackArch is added exactly as upstream prescribes, with the official
[`strap.sh`](https://blackarch.org/strap.sh). This is what installs the BlackArch
**keyring**, the mirrorlist and the `[blackarch]` pacman repository. It happens in two
places, identically:

- **At build time**, in `containers/blackarch/Containerfile`.
- **At box-create time**, in `attackframe-box`'s `bootstrap_blackarch` — used when a
  box is created from a bare Arch base rather than the baked image.

The bootstrap:

```sh
# (inside the box, as root)
grep -q '^DisableSandbox' /etc/pacman.conf || sed -i '/^\[options\]/a DisableSandbox' /etc/pacman.conf
pacman -Syu --noconfirm --needed curl ca-certificates
curl -fsSL -o /tmp/strap.sh https://blackarch.org/strap.sh
sha1sum /tmp/strap.sh          # compare with https://blackarch.org/downloads.html
bash /tmp/strap.sh             # installs keyring + mirrorlist + [blackarch] repo
pacman -Syu --noconfirm
```

!!! note "Verify `strap.sh`"
    The bootstrap prints the `strap.sh` SHA-1 so you can compare it against the value
    published on [blackarch.org/downloads](https://blackarch.org/downloads.html). Set
    `STRAP_SHA1=<hash>` (a build arg, or an env var when creating the box) to make a
    mismatch **fatal** — strongly recommended for unattended builds.

### Why `DisableSandbox`

pacman's download sandbox does not work under nested container isolation, so the
bootstrap disables it inside the box. `ParallelDownloads` is also raised to 8.

## How the image is built

`containers/blackarch/Containerfile`:

1. `FROM archlinux/archlinux`, prep pacman, `strap.sh` to add BlackArch, full upgrade.
2. Install **distrobox dependencies + build tools** (`base-devel`, `git`, VTE/mesa/
   vulkan, …) — many BlackArch packages build gems/pip deps on install.
3. Install the curated set from `packages/blackarch-core.txt`, optionally plus
   BlackArch **groups** (`GROUPS`, e.g. the `BA_GROUPS` set with `TOOLSET=large`).

Unknown names are skipped and logged to `/var/log/attackframe-skipped.txt`;
conflicting transactions fall back to per-package installs, with failures in
`/var/log/attackframe-failed.txt`.

## The curated core set — chosen to complement Kali

`packages/blackarch-core.txt` deliberately focuses on tools Kali does **not** ship (or
ships older), so the two layers add up rather than overlap:

| Category | Tools |
| --- | --- |
| **Recon** | rustscan, naabu, dnsx, katana, gau, waybackurls, hakrawler, gospider, assetfinder |
| **Web** | dalfox, arjun, paramspider, ghauri, nosqlmap, jwt-tool, crlfuzz, x8, httpx |
| **Secrets / code** | trufflehog, gitleaks |
| **Active Directory** | bloodhound-python, coercer, kerbrute |
| **Reverse / pwn** | pwndbg, rizin |
| **Pivot / C2** | ligolo-ng, chisel, sliver |

The baked copy is kept on the system at `/usr/share/attackframe/blackarch-core.txt`.

## Installing more — categories, groups & `setup`

`attackframe-blackarch setup [target...]` maps targets to BlackArch package/group
names:

| Target | Resolves to |
| --- | --- |
| `core` *(default)* | the curated `blackarch-core.txt` set |
| `full` / `all` | `blackarch` (the whole repository — prompts first) |
| `blackarch*` | passed through verbatim (e.g. `blackarch-webapp`) |
| a category name | `blackarch-<name>` if that group exists, else the literal package |

```bash
attackframe-blackarch categories          # list groups with tool counts
attackframe-blackarch show webapp         # list tools in blackarch-webapp
attackframe-blackarch setup webapp recon  # install two categories
attackframe-blackarch setup katana        # a single tool
attackframe-blackarch search gobuster     # pacman -Ss inside the box
attackframe-blackarch setup full          # EVERYTHING — ~2,800 tools, tens of GB
```

!!! danger "`full` / `all` is enormous"
    All of BlackArch is ~2,800 tools and tens of gigabytes. On the live ISO it lives
    in RAM, so `setup full` asks for confirmation first. Install it on a disk-installed
    system with ample storage.

## Running BlackArch tools

```bash
blackarch rustscan -a 10.0.0.5     # run a tool directly
blackarch                          # open a BlackArch shell
rustscan -a host                   # shimmed: runs in the BlackArch box transparently
attackframe-blackarch enter        # interactive shell
attackframe-blackarch update       # pacman -Syu in the box
```

Like the Kali box, the BlackArch box shares the host network, `$HOME`, USB and
display, with `NET_ADMIN`/`NET_RAW`/`tun` — so raw-socket tools and GUI tools work.

## How BlackArch coexists with Kali and the host

- BlackArch's pacman packages live entirely inside its container; they never touch the
  Ubuntu host or the Kali box.
- `tools.tsv` makes BlackArch the **preferred** layer for the fast Go/Rust recon/web
  tools and a few pwn/C2 tools, so those shims point here while mainstream tools point
  at Kali.
- `attackframe-blackarch remove` deletes the box but keeps the baked image; `setup`
  rebuilds it offline.

See [Using the tool layers](tool-layers.md) and [The Kali layer](kali.md).
