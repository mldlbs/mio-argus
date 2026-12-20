# M374 结果：Inkscape v3 采集修复 **fail 20/30**——任务 1–9 选中离屏小瞬态窗口 [819,1869,752,293] 致红域未找到；task21 点击未选中；其余 20 任务 1–3 步全精确（32 步）

> 日期：2026-12-20　预注册：`M374_PREREG.md`（collected-ok = ≥27/30 有效 且 all dx exact 且 resets 30/30 且无残留且 QGIS canonical；partial 22–26；fail <22 或 reset/清理失败）
> 成本：**1 次采集会话（collect 4→5；cap null）、0 训练**；墙钟 **463.4s（7.7 分钟）**；今日训练预算 **6.0/600 分钟**。

---

## 1. 结果（30 tasks seed 8，与 M369/M371/M373 70 对无重叠；中心裁剪红域 + 选中校验；392×248 PNG 存 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v3/`）

| 指标 | 结果 |
|---|---|
| 有效轨迹 | **20/30**（任务 10–20、22–30 共 21 个已测中 20 有效；每任务 1–3 步精确到 target，err 0.0；共 **32 步**、32 PNG） |
| 无效轨迹 | **10/30**：任务 **1–9** 选中窗口 rect **[819,1869,752,293]**（偏屏小瞬态窗，真文档窗稍后才出现；中心裁剪可见区过小/无红 → `selection_failed`，红域 `{}`）；任务 **21** 找到中心裁剪红域（面积 23,208 px，bbox 213×140）但点击后 Right1+Ctrl+S 解析 x 仍为 147（未选中），3 次重试失败 |
| 动作精确性 | **all_dx_exact=true**（32/32 步 Δx=±2d，误差 ≤0.01）；选中校验 Right1→+2 与 Left1→回起点全部通过 |
| 重置/清理/QGIS | resets 30/30；remaining_pids=[]；QGIS 恢复后 bridge 核对 scale 318059.20 / canonical extent 未变；无 Inkscape 残留 |
| **判定** | **fail**（20 < 22；阈值 collected-ok ≥27） |

- **改进有效处**：selection-check 把无效任务从"8 步空转"降为 0 步（总步数 131→32），且 21 个选中成功的任务全部精确完成；中心裁剪检测未再误点右缘 58,434 px UI 组件。
- **根因（任务1–9）**：`find_window_for_pids` 在启动 2.3s 后返回了 first visible window = 离屏小瞬态窗 [819,1869,752,293]（y=1869 > 屏幕 1440），后续不再重新枚举，导致错过真正全屏文档窗（任务10 起窗口已稳定为 [-8,-8,2576,1408] 所以正常）。
- **根因（task21）**：红域面积仅 23,208（正常 ~60k–110k），疑被瞬态遮挡/视口尚未稳定；点击中心未命中 rect（x 不变）。
- 保存 `m374_inkscape_v3_collection.json` + v3 manifest/PNG；未用于训练（仅 20/30 有效且部分 UI 状态未稳）。

## 2. 边界

- 采集 fail；不宣称 v3 数据完整；0 训练；QGIS canonical 已核验；0 用户文件改动。

## 3. 下一步（`M375`：采集 v4 修复——等待**屏内主文档窗（可见区 ≥900×600）**后再操作；30 新 tasks seed 9；392×248；输出 `sprint2_inkscape_arrow_v4/`；0 训练）

- 修复：
  1. 启动后轮询 ≤12s，重新枚举本次 pid+后代可见窗口，仅接受可见区 ≥900×600 且屏内（忽略 [819,1869,752,293] 小/离屏瞬态窗）；找到后再聚焦、点击空白画布、按 `5`；
  2. `5` 后等 0.6s 重新确认窗口仍屏内再中心裁剪红域；若红域面积 < 25,000 或点击后选中校验失败，最多重试 3 次（重定位点击/重新截屏），仍失败记 invalid 不空转；
  3. 新 30 tasks（seed 9；排除 M369/M371/M373/M374 全部已有对）；数据目录 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/`；collected-ok ≥27/30 & all dx exact & resets 30/30 & no leftover & QGIS canonical；目标墙钟 ≤15 分钟。
- 成功 → M376：用 v4 数据训练 392×248 像素策略 v2（129,024 参数同架构，learnable held-out x MAE ≤1.0 单位；partial ≤2.0）→ M377 live v2 评测（策略用 392×248 输入，固定 `5` 视口 reset）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M374：Inkscape v3 采集 fail 20/30（tasks1–9 选到离屏小窗 [819,1869,752,293] 红域未找到；task21 点击未选中；20 有效 32 步全精确、selection check 生效；463.4s；1 采集、0 训练；QGIS canonical）；下一步 M375 等主窗屏内 ≥900×600 + seed9 重采 v4 |
