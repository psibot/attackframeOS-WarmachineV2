Warmachine wallpapers + icon themes bundle
==========================================
Extract at the repo ROOT (attackframeOS-WarmachineV2/), overwriting nothing important:
    cd ~/Git/development/attackframeOS-WarmachineV2
    unzip -o warmachine-assets.zip
    bash _warmachine-assets/install.sh      # appends the 20 names to names.tsv

Contents:
  assets/wallpapers/*.svg           20 new 4K wallpapers (cyberpunk / SIGINT / radar)
  assets/icon-themes/AttackFrame-Warmachine/   HUD line-art icon theme
  assets/icon-themes/AttackFrame-Cyber/        neon fill icon theme
  _warmachine-assets/names.add.tsv  the 20 slug<TAB>name lines for names.tsv
  _warmachine-assets/install.sh     idempotent names.tsv updater

The build (build-in-container.sh) renders each wallpaper SVG at 3840x2160 and copies
every assets/icon-themes/AttackFrame-* theme into the image, so no build changes are needed.
