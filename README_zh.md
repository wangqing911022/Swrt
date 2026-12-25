# Swrt

Swrt 是基于 ImmortalWrt 的 Airoha AN7581 PON 光猫轻量固件，面向 FiberHome HG5585F CU、Nokia XG-040G-MD 和 ZNXT ZN504XG-D 三个机型，由 GitHub Actions 自动编译并发布到 GitHub Releases。

[English](README.md) | 简体中文

## 支持机型

| 机型 | Profile | NPU / Wi-Fi |
| --- | --- | --- |
| FiberHome HG5585F CU | `fiberhome_hg5585f-cu` | Airoha NPU + MT7916 NPU/WED 栈 |
| Nokia XG-040G-MD (UBI) | `nokia_xg-040g-md-ubi` | 禁用 NPU 节点（无 MT7916） |
| ZNXT ZN504XG-D | `znxt_zn504xg-d` | 禁用 NPU 节点（无 MT7916） |

三个镜像均内置 LuCI、HomeBox、taskplan、ttyd、PassWall（见 `configs/release.config`）。

## 下载

Releases：<https://github.com/wangqing911022/Swrt/releases>

每个 Release（`Swrt <tag>`）提供：

- `Swrt-<机型>-<内核>-<日期>-sysupgrade.itb`：对应机型的 sysupgrade 镜像
- `sha256sums`

校验：

```sh
sha256sum -c sha256sums --ignore-missing
```

## 刷写

已运行 Swrt/ImmortalWrt：LuCI → 系统 → 备份/升级 → 选择 `...-sysupgrade.itb`，大版本升级建议不保留配置。

原厂固件首次刷写：先用 [AN758x-Stock2UBI](https://github.com/pbs05/an758x-stock2ubi) 备份原厂分区并刷入 UBI 布局，再刷 [AN758x U-Boot](https://github.com/pbs05/uboot-an758x)，之后通过 U-Boot Web 或 tftpd 刷入 sysupgrade 镜像。

刷完后通过 U-Boot Web 或 LuCI → 网络 → PON → 配置 → PON board data 恢复原厂校准/身份数据：

- FiberHome：先用 [FiberHome Factory](https://github.com/pbs05/fiberhome-factory) 转换 `factory` 备份，再恢复 `factory`。
- Nokia XG-040G-MD：恢复 `bosa`、`ri` 分区。
- ZNXT ZN504XG-D：将 `reservearea` 备份恢复到 `factory`。

刷写前务必备份原厂固件和校准数据，切勿刷入其他机型的镜像。

## 通过 GitHub Actions 编译

- 将本仓库推送/复刻到 GitHub，并启用 Actions。
- Actions → Release Swrt → Run workflow：填写 `tag`（如 `20261225`），`prerelease` 默认勾选。工作流会在 ubuntu-24.04 上编译三个机型（约 3 小时），上传镜像并创建/更新 Release `Swrt <tag>`。
- 工作流会自动打上 NPU/MT7916 相关补丁、机型默认配置并生成 `.config`（见 `.github/workflows/release.yml`）；下载缓存与 ccache 会在多次构建间复用。

## 本地编译

以 `.github/workflows/release.yml` 的 build job 为准。本地流程概要：

```sh
sudo bash -c 'bash <(curl -s https://build-scripts.immortalwrt.org/init_build_environment.sh)'
git clone https://github.com/wangqing911022/Swrt.git && cd Swrt
./scripts/feeds update -a && ./scripts/feeds install -a
# 按 release.yml 中 “Apply vendor MT7916 NPU/WED stack” 至 “Configure Swrt” 的步骤
# 打补丁/默认配置并生成 .config
cp configs/an7581.config .config   # 再追加 configs/release.config（见 release.yml）
make defconfig
make -j$(nproc)
```

产物位于 `bin/targets/airoha/an7581/`。

## CI

`.github/workflows/ci.yml` 会在 push 和 pull request 时运行 actionlint，并运行 `scripts/ci_check.py` 做仓库一致性检查。

## 致谢

ImmortalWrt、PonWrt (pbs05)、qwe-qaq/ponwrt（MT7916 NPU/WED 栈）、Enceka（luci-app-airoha-npu）、sirpdboy（luci-app-taskplan）。
