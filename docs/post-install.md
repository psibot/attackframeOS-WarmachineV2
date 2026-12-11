# First boot & post-install

Several setup steps run at **boot** rather than at ISO build time, so nothing collides
with files owned by packages. This is handled by
`attackframe-firstboot` (`attackframe-firstboot.service`), which runs on every live
boot (fresh overlay) and once on an installed system.

## What first boot does

### Container storage

On the live ISO the root is an overlay over squashfs, and Docker's overlay storage
can't sit on top of another overlay — so first boot gives Docker and containerd a
**tmpfs** (RAM) store before `docker.service` starts.

!!! tip "Persistent Docker storage on a live USB"
    Loading a baked image briefly needs about **twice its size in RAM**, and the core
    images are several GB. For a live USB, make a partition (on the USB's free space or
    any disk) and label it **`AF-DOCKER`**:

    ```bash
    sudo mkfs.ext4 -L AF-DOCKER /dev/sdX3
    ```

    First boot detects the `AF-DOCKER` label and uses it for Docker storage instead of
    RAM, so boxes and images persist across boots. On a disk-installed system this is
    moot — Docker uses the real root filesystem.

### Desktop, launchers, theme

First boot applies the GNOME Shell theme (`attackframe-theme`), (re)generates the tool
launchers (`attackframe-launchers` and, with the radio layer, `attackframe-sigint-launchers`),
refreshes the icon caches and runs `dconf update`.

### Radio hardware

If the hardware udev rules are present, first boot reloads them and triggers USB
re-enumeration. On an **installed** system it also rebuilds the out-of-kernel
RTL8812AU driver for the running kernel in the background if the ISO's build didn't
match it.

### The live operator `ghost`

On the live ISO, casper creates `ghost` (autologin, passwordless sudo). First boot
then:

- sets the shell to zsh;
- adds `ghost` to `docker` (boxes without sudo prompts) and — with the radio layer —
  to `plugdev`, `dialout`, `bluetooth`, `wireshark` and `kismet`;
- logs the operator into the GNOME (AttackFrame) session rather than DragonOS's LXQt;
- seeds the operator home from `/usr/share/attackframe/skel` if needed.

On an installed system, first boot instead just records
`/var/lib/attackframe/firstboot.done` so these one-shot steps don't repeat.

## The operator account

| | Live ISO | Installed |
| --- | --- | --- |
| User | `ghost` (autologin) | the name you chose at install |
| Shell | zsh | zsh |
| sudo | **passwordless** | normal (password) |
| `docker` group | yes | yes, unless `--no-docker-group` |
| radio groups | plugdev, dialout, bluetooth, wireshark, kismet | adm, dialout, plugdev, netdev, wireshark (+ docker) |

See [Hardening & security posture](hardening.md) for what the `docker` group and
passwordless sudo imply.

## Creating the tool boxes

Nothing about Kali or BlackArch runs until you ask for it. The first invocation of a
box (or a shimmed tool) loads the baked image into Docker and creates the distrobox
container:

```bash
attackframe-box status      # see whether the boxes exist / images are loaded
kali nmap --version         # creates the kali box on first use
blackarch rustscan --version
```

See [Using the tool layers](tool-layers.md).
