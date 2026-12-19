# M366 结果：Inkscape 缩放→SVG namedview 校验链路 **fail**（Ctrl+S 后 SVG 仍 351B 原始 plain SVG、无 namedview；zoom 不可外部读取）

> 日期：2026-12-20　预注册：`M366_PREREG.md`（calibration-ok = SVG 可解析且 zoom 正向相对变化 ≥5% 且反向回到基线 ±2% 且无残留 pid；partial = zoom 变化可测；fail 其他）
> 成本：**0 训练、0 采集**；live ~10s；今日训练预算 **5.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（Inkscape pid 34684 打开 `m366_work.svg` 副本；窗口最终 [-8,-8,2576,1408] 全屏渲染 std 38.28/1950 色；0 残留）

| 步骤 | 动作 | SVG 大小 | namedview zoom |
|---|---|---:|---|
| baseline Ctrl+S | 无（视图/未修改） | 351 B | 无 namedview |
| action A | Ctrl+wheel up ×3（无变化回退 `+`×3） | 351 B | 无 namedview |
| action B | 反向 Ctrl+wheel down ×3 / `-`×3 | 351 B | 无 namedview |
| base 文件未改 | `m365_probe.svg` 不变 ✅ | — | — |
| 清理 | 仅终止 pid 34684+26212；remaining=[] ✅ | — | — |

- **预注册判定 fail**：plain SVG 无 `sodipodi:namedview`；Ctrl+S 对未脏文档/视图缩放不落盘（文件大小始终 351B），且窗口被最大化到全屏导致点击坐标落在右下状态栏；视图缩放无法作为外部可验证状态。**停止视图 zoom 校验路线。**
- 0 训练/0 采集；临时副本仅在 `artifacts/computer_use/m5v/inkscape_scratch/`；QGIS pid 7508 未触碰。

## 2. 边界

- 标定失败；不宣称 Inkscape 像素任务成立；无训练/采集。

## 3. 下一步（`M367`：改校验为**文档对象状态**——像素点击选中 rect → 方向键 nudge → Ctrl+S → SVG `rect@x/y` 外部校验 → 反向 nudge 回基线；0 训练/0 采集）

- 根因修复：视图缩放不标脏文档、不落盘；改为**编辑对象**（移动 rect）会标脏文档并写回 SVG（verifier 直接读 XML 属性），且像素点击+方向键是像素-only 可逆动作，更接近 Sprint 2 编辑任务。
- M367 预注册草案（blocking-instrument，0 训练/0 采集，≤10 分钟）：
  - 用 `m365_probe.svg` 副本 `m367_work.svg`；启动 Inkscape；窗口在屏内即可（≥800×500 不再强行 MoveWindow，避免最大化/坐标错位）；
  - 截窗按颜色定位红色 rect（r>150,g<90,b<90）质心/bbox；兼容最大化窗口；
  - 像素点击红色 rect 中心选中；方向键 Right ×N（N=10，记录实际）；等 0.4s；Ctrl+S；等 0.8s；解析 SVG `rect@x`（id=probe_rect）与文件大小/namedview；记录 delta；
  - 反向 Left ×10；Ctrl+S；解析 x 是否回到基线 ±0.01；清理仅本次 pid；
  - 判据 **calibration-ok = 红色 rect 可视且点击后 Ctrl+S 使 rect@x 变化 |Δ|≥0.5 且反向 nudge 后回基线 ±0.01 且 SVG 可解析且无残留 pid；partial = rect@x 变化但反向未回；fail = 无变化/定位/保存失败**；记录实际。
- 若 calibration-ok：M368 采 Inkscape 拖拽/移动对象任务数据（初始位置→目标位置，像素观测+SVG 终局验证）→ 训练像素策略 → live 评测，落地 Sprint 2 首个非地图非 Electron 像素任务；若 fail 连续两次：换 Scribus/KiCad/FreeCAD 候选。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M366：Inkscape 缩放→namedview 校验链路 fail（Ctrl+S 不落盘视图状态、无 namedview、文件恒 351B；窗口最大化坐标偏差）；0 训练/0 采集；停止 zoom 校验，下一步 M367 改为对象编辑（点击 rect→方向键 nudge→SVG rect@x 校验→反向回基线） |
