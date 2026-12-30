# luci-app-airoha-npu 补丁（移植自 PonWrt，保留手动超频、不做自动超频）

Swrt 在 `.github/workflows/release.yml` 构建前拉取 `Enceka/luci-app-airoha-npu`
的固定提交，并应用本目录中的补丁。上游包本身是 Apache-2.0；`safe-controls.patch`
来自 [Snowail/PonWrt-Firmware-with-Autoupdater](https://github.com/Snowail/PonWrt-Firmware-with-Autoupdater)
的 `tools/npu/`（MIT，见 `LICENSE.PonWrt`）。

**范围说明：**
- 保留**手动**受控超频：用户主动展开“高级硬件超频”、勾选风险确认、点击“申请授权”获得一次性
  token（30 秒有效）、再在确认弹窗中确认后才写入 PLL，只允许在板型/温度白名单内上探一个
  50 MHz 档位，并校验回读与尽力回滚。
- **不做自动超频**：不写 UCI、不持久化、开机不自动重放 PLL 设置（同时删除上游
  `init.d`/`uci-defaults`），也不引入 8 秒超频压力测试 / U-Boot 启动档位试验。

## 上游基线（不要随意改动）

| 项 | 值 |
| --- | --- |
| 仓库 | https://github.com/Enceka/luci-app-airoha-npu |
| 提交 | `6bfd3877bae156ce6376cedf307259eccd1693b2` |
| 版本 | `1.4.0-r1` |
| 源码包 SHA-256 | `e5b61bbd5669113f064a370440ac591ee7bce75c08be0190972ef7b98fd77892` |

补丁锚点按 `--fuzz=0` 精确匹配，上游一变动就会在 CI 里直接失败，不会静默半应用。

## 文件说明

| 文件 | 作用 |
| --- | --- |
| `safe-controls.patch` | PonWrt 1.4.0-r2 安全加固：rpcd 缓存/命令注入加固与输入校验；新增 `getTokenInfo` 只读诊断；CPU 调频（governor/min/max/reset）改为运行时受控写入，不再写 `/etc/config/cpufreq`；PLL 超频改为一次性授权 token + 板型/温度白名单 + 回读校验/回滚（仅手动触发） |
| `swrt-runtime-hint.patch` | Swrt 新增：把过时的 “Governor and frequency limits are saved to /etc/config/cpufreq and re-applied at boot.” 提示改为 `CPU frequency changes are runtime-only and reset on reboot.`（对应 `zh_Hans.po` 末尾新增 msgid） |
| `zh_Hans.po` | 上游 `po/zh_Hans/airoha-npu.po` 的超集（230 条，覆盖状态页与安全/手动超频控件），并追加 1 条运行时提示译文；SHA-256 `c1ef960c5fc08348017f8d077c5e4e32f448c782a0e6ae640177c3a3d49bd522`（上游原始文件哈希为 `db71c460307f932c3239b41d80a02cd3dbbdf046cb9885cf008058543c99517e`，`inputs.json` 中的 `83f3d7…` 已过时） |
| `inputs.json` | 上游来源与版本记录，仅供参考 |

## CI 应用顺序

1. 下载并校验上游源码包（固定提交与 SHA-256）。
2. `patch -p1 --batch --forward --fuzz=0 < patches/airoha-npu/safe-controls.patch`。
3. `patch -p1 --batch --forward --fuzz=0 < patches/airoha-npu/swrt-runtime-hint.patch`。
4. 删除上游的 `root/etc/init.d/airoha-npu` 与 `root/etc/uci-defaults/90-airoha-npu`：
   Swrt 的 `package/emortal/cpufreq` 是 `/etc/config/cpufreq` 的唯一持久化写入方，
   本插件只保留运行时控制，避免开机自动应用频率设置及两边互相覆盖。
5. 用 `zh_Hans.po` 覆盖 `po/zh_Hans/airoha-npu.po`。
6. 校验：`node --check status.js`、`sh -n luci.airoha_npu`、ACL/menu JSON 合法。

## 行为预期

- **只读状态**：SoC/NPU/PPE 硬件流表、Frame Engine/QDMA、PSE 队列、CPU 频率与温度、
  内存/预留区、Wi-Fi/CDM4、在线客户端与流表、Token 诊断。
- **运行时 CPU 调频**：governor / 最小最大频率 / 重置，均在原厂频率表范围内，重启后恢复默认。
- **手动超频**：页面“高级：硬件超频”折叠区。仅 `nokia,xg-040g-md-ubi`（en7581）与
  `nokia,xg-040g-mf-ubi`（an7583）在白名单内；Swrt 三个机型中只有 Nokia XG-040G-MD (UBI)
  显示可用，FiberHome HG5585F-CU 与 ZNXT ZN504XG-D 会显示 `oc_available=false`。
  全部步骤需要人工触发，无任何后台/自动流程；重启后 PLL 回到原厂值。
- 已核实 Swrt 具备前提：`CONFIG_KERNEL_DEBUG_FS=y`、`CONFIG_KERNEL_DEVMEM=y`、
  `CONFIG_BUSYBOX_CONFIG_DEVMEM=y`、`AIROHA_THERMAL`、`CPU_FREQ`/
  `ARM_AIROHA_SOC_CPUFREQ`、`NET_AIROHA_NPU`，且 CI 已带 qwe-qaq 的 931 PPE 诊断补丁。

未移植（依赖 PonWrt 专有 UI 框架）：`tools/graphite/patch-npu.py` 皮肤，以及
`optical-status.js` / `switch-ports.js` / `device-system.js` 等页面。
