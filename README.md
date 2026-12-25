# Swrt

Swrt is a lightweight ImmortalWrt-based firmware for Airoha AN7581 PON devices, built by GitHub Actions and published as GitHub Releases.

English | [简体中文](README_zh.md)

## Supported devices

| Device | Profile | NPU / Wi-Fi |
| --- | --- | --- |
| FiberHome HG5585F CU | `fiberhome_hg5585f-cu` | Airoha NPU + MT7916 NPU/WED stack |
| Nokia XG-040G-MD (UBI) | `nokia_xg-040g-md-ubi` | NPU node disabled (no MT7916) |
| ZNXT ZN504XG-D | `znxt_zn504xg-d` | NPU node disabled (no MT7916) |

All three images include LuCI, HomeBox, taskplan, ttyd and PassWall (see `configs/release.config`).

## Download

Releases: <https://github.com/wangqing911022/Swrt/releases>

Each release (`Swrt <tag>`) provides:

- `Swrt-<device>-<kernel>-<date>-sysupgrade.itb` — flashable sysupgrade image for each device
- `sha256sums`

Verify a download:

```sh
sha256sum -c sha256sums --ignore-missing
```

## Flash

Already running Swrt/ImmortalWrt: LuCI → System → Backup / Flash Firmware → select the `...-sysupgrade.itb` image. Uncheck "Keep settings" for major upgrades.

From stock firmware: back up the stock flash and install the UBI layout with [AN758x-Stock2UBI](https://github.com/pbs05/an758x-stock2ubi), then install [AN758x U-Boot](https://github.com/pbs05/uboot-an758x) and flash the sysupgrade image through U-Boot Web or tftpd.

After flashing, restore the stock calibration/identity data through U-Boot Web or LuCI → Network → PON → Configuration → PON board data:

- FiberHome: convert the `factory` backup with [FiberHome Factory](https://github.com/pbs05/fiberhome-factory) first, then restore `factory`.
- Nokia XG-040G-MD: restore the `bosa` and `ri` volumes.
- ZNXT ZN504XG-D: restore the `reservearea` backup to `factory`.

Back up stock firmware and calibration data before flashing, and never flash an image built for another device.

## Build with GitHub Actions

- Push or fork this repository to GitHub and enable Actions.
- Actions → Release Swrt → Run workflow: set `tag` (for example `20261225`); `prerelease` defaults to true. The workflow builds all three profiles on ubuntu-24.04 (about 3 hours), uploads the images and creates or updates the release `Swrt <tag>`.
- The build job applies the NPU/MT7916 patches, device defaults and config; see `.github/workflows/release.yml`. Download cache and ccache are reused between runs.

## Local build

The build job in `.github/workflows/release.yml` is the reference build. Local outline:

```sh
sudo bash -c 'bash <(curl -s https://build-scripts.immortalwrt.org/init_build_environment.sh)'
git clone https://github.com/wangqing911022/Swrt.git && cd Swrt
./scripts/feeds update -a && ./scripts/feeds install -a
# Apply the patches/defaults from "Apply vendor MT7916 NPU/WED stack" through
# "Configure Swrt" in .github/workflows/release.yml to generate .config.
cp configs/an7581.config .config   # then append configs/release.config (see release.yml)
make defconfig
make -j$(nproc)
```

Output: `bin/targets/airoha/an7581/`.

## CI

`.github/workflows/ci.yml` runs actionlint and the repository consistency check (`scripts/ci_check.py`) on pushes and pull requests.

## Credits

ImmortalWrt, PonWrt (pbs05), qwe-qaq/ponwrt (MT7916 NPU/WED stack), Enceka (luci-app-airoha-npu), sirpdboy (luci-app-taskplan).
