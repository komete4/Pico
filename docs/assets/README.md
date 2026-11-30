# README image sources

These are real, unaltered native-theme browser captures, not design mockups or
previews of CabrOS. The README selects the matching light/dark capture through
GitHub's supported HTML `picture` element.

- Source: [successful PR #10 functional/theme run 46326933592](https://github.com/komete4/Pico/actions/runs/46326933592), associated with PR head `245c0d8d2f0f3f75eaaeb4660b45f7f4500a31ac`.
- Actual CI checkout: synthetic PR merge `4f2ad905b4ab21ebf3cf6b9ed5c89831183ce7cf`, recorded in the theme job log.
- Artifact: `native-theme-evidence`, ID `15336019100`, captured 2026-11-30.
- Artifact ZIP SHA-256: `ec2182042dff4a8c49e4b38c4cce9089c5f2f16b35c22447991a46477b53dbf2`.
- Original files: `light-desktop-home.png` and `dark-desktop-home.png`.
- Capture: Chromium `159.0.8154.6`, Playwright `1.65.1`, native package at `http://localhost:8080/`, 1280×900 CSS viewport, device scale 1, full page 1280×1289 pixels. The artifact's `summary.json` records all 40 native scenarios passing.
- The native content and theme at that PR head are byte-identical to the README's base, `91f7b30e8a895fd3457710d3e52ad12a6444f91a`, in `distribution/site/content` and `distribution/site/themes/default`.

The local WebP files preserve every decoded RGB pixel at the original dimensions
(lossless encoding; no crop, resize, retouching, added browser frame or compositing).

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [native-home-light.webp](native-home-light.webp) | 47,432 | `601cf30f302bdb7cf646bf5f03d9f732ef1c96d8af7076b0d892b081532e9551` |
| [native-home-dark.webp](native-home-dark.webp) | 48,340 | `6f51b08facdfb5773e5f0b923404d4556ee03f008f039e25973475cc49d5763a` |

Original PNG SHA-256:

- Light: `0bb122f1086d3ae87e703458b0106478eb8ab81946f605839fccbc184612d622`.
- Dark: `8f7c4c2f941955d411092301863b0c4ebf787ac74b855412d43c5a79ba75f1a6`.

These documentation assets are outside the native installation builder's explicit
source selection. Original Pico authorship and MIT licensing remain applicable.
The previous historical image remains available through the
[original upstream README](../revival/history/UPSTREAM-README.md).
