# Using the Kali & BlackArch tool layers

The two arsenals are managed by one script, `attackframe-box`, with thin front-ends:
`attackframe-kali`, `attackframe-blackarch`, the bare `kali` / `blackarch` runners,
and the combined `attackframe-arsenal`. This page covers driving both layers; the
[Kali](kali.md) and [BlackArch](blackarch.md) pages go deeper on each.

!!! warning "Authorised use only"
    Everything below installs and runs offensive security tooling. Use it only
    against systems you own or are explicitly authorised to test.

## The commands

| You type | What happens |
| --- | --- |
| `kali <cmd>` | run `<cmd>` in the Kali box (no args → a Kali shell) |
| `blackarch <cmd>` | run `<cmd>` in the BlackArch box (no args → a BlackArch shell) |
| `nmap …`, `rustscan …` | a **shimmed** tool runs in its box transparently |
| `attackframe-kali <command>` | manage the Kali box (alias: `attackframe-box kali …`) |
| `attackframe-blackarch <command>` | manage the BlackArch box |
| `attackframe-arsenal …` | one front-end over both layers |

`attackframe-box` picks how to reach Docker automatically: directly when you are root
or in the `docker` group, otherwise via `sudo`. distrobox refuses to run under `sudo`,
so when invoked as root it hands the box back to the invoking user; members of
`docker` drive it rootless, everyone else gets a `--root` (sudo) box.

## First use: boxes are created on demand

Nothing is running until you ask for it. The first time you invoke a box (or a shimmed
tool), `attackframe-box`:

1. loads the baked image from `/usr/share/attackframe/images/<layer>.tar` into Docker
   (one-time, ~a minute), or pulls the upstream base if no image is baked;
2. creates the distrobox container with `NET_ADMIN`, `NET_RAW` and `/dev/net/tun`;
3. waits for distrobox's first-run init to finish;
4. (BlackArch only, if the box was created from a bare base) bootstraps the BlackArch
   repo with `strap.sh`.

```bash
attackframe-box status       # box / image state for both layers
```

```text
  kali       box: not created         image: baked, loads on first use
  blackarch  box: not created         image: baked, loads on first use
```

## Installing more tools

Each layer's `setup` takes **targets** — curated sets, metapackages/categories, or raw
package names:

```bash
attackframe-kali setup                 # the curated core set (default)
attackframe-kali setup default         # the kali-linux-default metapackage
attackframe-kali setup tools-wireless  # a Kali tool metapackage
attackframe-blackarch setup webapp     # a BlackArch category (→ blackarch-webapp)
attackframe-blackarch setup full       # ALL of BlackArch (~2,800 tools; prompts first)
```

Or use the combined front-end, which routes each item to the right layer:

```bash
attackframe-arsenal install kali:default kali:tools-wireless ba:webapp ba:recon
attackframe-arsenal install katana rustscan seclists   # bare names auto-routed
```

Bare-name routing: a name that is a BlackArch category goes to BlackArch; otherwise if
it is an apt candidate it goes to Kali; otherwise it falls back to BlackArch.

## Putting box tools on your PATH (shims)

`tools.tsv` tools are shimmed automatically. To expose any other box binary on the
host PATH:

```bash
attackframe-kali export burpsuite        # /usr/local/bin/burpsuite → kali box
attackframe-blackarch export sliver      # → blackarch box
attackframe-kali unexport burpsuite      # remove the shim
attackframe-box sync                     # re-index both boxes, rewrite all shims + launchers
```

A shim never overwrites a real host file, and a native host tool of the same name
always wins. After `sync`, the GNOME app-grid launchers are regenerated too.

## Day-to-day

```bash
attackframe-kali enter            # interactive Kali shell
attackframe-blackarch search gobuster
attackframe-arsenal search nuclei # search BOTH layers
attackframe-arsenal update        # update the host and both boxes
attackframe-arsenal menu          # interactive menu
attackframe-kali remove           # delete the box (the baked image stays)
```

## Which layer owns a tool?

- **Kali** is the default for most mainstream tools (`nmap`, `burpsuite`, `metasploit`,
  `wireshark`, `impacket`, `bloodhound` …).
- **BlackArch** is preferred for the fast Go/Rust recon and web tooling and a handful
  of pwn/C2 tools that Kali ships older or not at all (`rustscan`, `katana`, `naabu`,
  `dalfox`, `trufflehog`, `sliver` …).

The preferred layer per tool is recorded in `tools.tsv`; shim resolution tries that
layer first, then Kali, then BlackArch. See [Architecture](architecture.md#tool-shims-and-toolstsv).
