# M365 结果：Sprint 2 非地图/非 Electron 启动 **open-render-ok**——Inkscape 临时 SVG 文档窗成功移回屏内渲染（std 36.3 / 848 色；`--query-all` 3 行；0 残留）

> 日期：2026-12-20　预注册：`M365_PREREG.md`（open-render-ok = 可见区域 ≥800×500 且 std≥5 且颜色≥20 且 SVG 可解析且 CLI 可用 且无残留 pid）
> 成本：**0 训练、0 采集**；live ~8s；今日训练预算 **5.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（Inkscape 1.4.4 `C:\Program Files\Inkscape\bin\inkscape.exe` 打开 `artifacts/computer_use/m5v/inkscape_scratch/m365_probe.svg`：400×300 rect+circle）

| 项 | 结果 |
|---|---|
| 窗口 | `m365_probe.svg - Inkscape`，class `gdkWindowToplevel`，pid 23012 |
| 移回屏内 | ✅ `MoveWindow(80,80,1200,800)` + restore；rect [80,80,1200,800]（原启动窗偏屏 y>1440） |
| 渲染 | mean_gray **233.24**、std_gray **36.3**、量化颜色 **848**（可见区域 1200×800） |
| UIA 2 层具名数 | 4（辅助证据；策略不用 UIA） |
| SVG 解析 | ✅ 2 对象（probe_rect / probe_circle） |
| `inkscape.com --query-all` | ✅ returncode 0、3 行（svg1,38,38,314,214；probe_rect,38,38,184,124；probe_circle,208,108,144,144） |
| 清理 | 仅终止本次 pid 23012 + 子 24904；remaining=[] ✅ |
| **判定** | **open-render-ok** |

- 首跑脚本因启动/瞬态窗口句柄失效在 `GetWindowRect` 抛异常（pid 20536 已自行退出、无残留）；修复为等待后按 pid 重新枚举 live 窗口 + 稳定 rect 检查 + finally 清理后重跑成功（记录在案）。
- 现有 QGIS pid 7508 未被触碰；未点击/输入/保存用户文件；临时 SVG 在 `artifacts/computer_use/m5v/inkscape_scratch/`。

## 2. 边界

- 仅启动/渲染/CLI/清理探针；未标定任何像素任务、未训练、未采集；Inkscape 的像素任务可行性见下一步。

## 3. 下一步（`M366`：Inkscape 像素可逆任务标定——滚轮/`+` 改变画布视图缩放 → Ctrl+S → SVG namedview `inkscape:zoom` 外部校验；0 训练/0 采集）

- 动机：M365 已确认窗口可在屏内渲染与 SVG 外部验证可用；下一步验证 **像素动作（画布滚轮 / 键盘快捷键）→ 可验证视图状态（保存后 SVG 的 `inkscape:zoom`）** 的可逆链路，为 Sprint 2 像素-only 闭环控制（类似 QGIS 画布缩放）提供任务基座。
- M366 预注册草案（blocking-instrument，0 训练/0 采集，≤10 分钟）：
  - 备份基线 `m365_probe.svg`，重新启动 Inkscape 文档窗移回屏内 (80,80,1200,800)；
  - 基线：先 `Ctrl+S`（或读取初始 SVG）解析 `sodipodi:namedview/@inkscape:zoom` 与 `@inkscape:cx/cy`；
  - 动作 A：鼠标移至画布中心，`Ctrl+滚轮上` 若干格（或 `+` 键若干次）改变视图缩放；等 0.5s；`Ctrl+S`；等 0.8s；再解析 SVG 的 zoom 变化；记录截图渲染；
  - 动作 B（可逆/不同剂量）：反方向 `Ctrl+滚轮下` 回到接近基线、保存、解析；
  - 判据 **calibration-ok = 动作后 SVG 可解析且 zoom 相对变化可测（≥5%）且反向动作可回到基线 ±2% 且无残留 pid**；partial = zoom 变化可测但反向/保存不完整；fail 无变化/CLI/窗口问题；记录实际。
- 若 calibration-ok：M367 采多任务数据（绘图画布/缩放）→ 训练像素策略 → live 评测，实现 Sprint 2 首个非地图非 Electron 任务；若 fail：换 Scribus/KiCad/FreeCAD 候选。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M365：Inkscape 文档窗像素标定 open-render-ok（移回屏内 [80,80,1200,800]、std 36.3/848 色、--query-all 3 行、无残留；首跑瞬态句柄异常已修复）；0 训练/0 采集；下一步 M366 验证滚轮/快捷键→SVG zoom 外部验证链路 |
