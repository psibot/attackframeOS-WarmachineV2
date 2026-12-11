# Installing to disk

The live ISO auto-logs in as the operator `ghost` and is fully usable, but Docker's
storage is in RAM. To get a persistent system, install to disk with
`attackframe-install` from the live session.

## The command

```bash
sudo attackframe-install /dev/sda --user ghost
```

```text
sudo attackframe-install /dev/nvme0n1 [--user NAME] [--hostname NAME] [--no-docker-group] [--yes]
```

| Flag | Meaning |
| --- | --- |
| `/dev/sdX` | target disk (the **whole disk is wiped**) |
| `--user NAME` | username for the new system (prompts if omitted; also prompts for the password) |
| `--hostname NAME` | hostname (default `attackframe`) |
| `--no-docker-group` | do **not** add the user to the `docker` group (see below) |
| `--yes` / `-y` | skip the confirmation prompts |

Run it with no disk to list the available disks.

!!! danger "The whole disk is wiped"
    `attackframe-install` repartitions the entire target disk with a fresh GPT —
    BIOS-boot (1 MiB) + EFI (512 MiB) + ext4 root. Everything on it is destroyed. It
    refuses to run against the disk currently holding the live medium, and asks you
    to re-type the disk name to confirm (unless `--yes`).

## What it does

1. **Finds the live image** (`casper/filesystem.squashfs`) on the mounted medium.
2. **Partitions and formats** the target: GPT with a BIOS-boot partition, a FAT32 EFI
   partition labelled `AF_EFI`, and an ext4 root labelled `attackframe`.
3. **Copies the system** by unsquashing the live image — this includes the baked
   Kali and BlackArch tool images, so the arsenals work offline on the installed box.
4. **Configures** `/etc/fstab`, hostname, a fresh machine-id, and purges the live-only
   `casper` package.
5. **Creates your user** with zsh as the shell, a password you set, and group
   membership (see below). Optionally copies the live `ghost` home into it.
6. **Installs the bootloader** for both BIOS and UEFI, Secure Boot included.

## Secure Boot

If the signed boot files are present
(`/usr/share/attackframe/secureboot/{shimx64,grubx64,mmx64}.efi`, included by the
build when Ubuntu's signed shim + GRUB were reachable), the installer sets up the
standard chain: Microsoft-signed **shim** → Canonical-signed **GRUB** → Ubuntu's
signed **kernel**. It writes the stub config to `/EFI/ubuntu` and `/EFI/BOOT`, and
registers an NVRAM boot entry on UEFI systems. This works with Secure Boot left **on**
for both the ISO and the installed system. If the signed files are absent, the ISO
needs Secure Boot turned off.

## The `docker` group

Your user is added to `adm`, `dialout`, `plugdev`, `netdev`, `wireshark` and — by
default — `docker`. Membership of `docker` lets the Kali/BlackArch boxes and the
app-grid launchers run without a password prompt.

!!! warning "`docker` membership is root-equivalent"
    Anyone in the `docker` group can gain root on the host through the Docker socket.
    This is the trade-off for frictionless tool launches. Use `--no-docker-group` to
    leave it out; the boxes then run through `sudo` instead. See
    [Hardening & security posture](hardening.md).

After install, remove the live medium and reboot. The Kali and BlackArch boxes are
created the first time you use them (`kali`, `blackarch`, or any shimmed tool name) —
the baked images load into Docker in about a minute each.

## Alternative: install onto an Arch target (postinstall)

For an Arch-native installation there is `attackframe-postinstall`, which turns a
fresh `archinstall` target into AttackFrameOS:

```bash
# 1. boot the AttackFrame live ISO
# 2. sudo archinstall     (Profile = minimal; keep the target mounted at /mnt; answer "no" to chroot)
sudo attackframe-postinstall /mnt
# 3. reboot
```

It repairs the CA certificate store on both the live system and the target, runs
BlackArch's official `strap.sh` inside the target, installs the same package set as
the live ISO, and copies the AttackFrame theme, wallpapers, icons, HUD and services.

!!! note
    `attackframe-postinstall` is an Arch-target path and is **not** part of the normal
    DragonOS/Ubuntu `attackframe-install` flow. The build drops it (and the
    pacman-era files) from the Ubuntu rootfs overlay; it ships in the repo for the
    Arch workflow.
