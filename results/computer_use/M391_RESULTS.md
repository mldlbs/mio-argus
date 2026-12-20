# M391 结果：reset relaunch fallback live 评测 **fail 5/10**——窗口几何漂移（Inkscape 以 996×1250 非全屏窗打开，训练截图为全屏 2560×1400）导致模型预测偏差/发散；另首跑触发 PyAutoGUI fail-safe 已修复

> 日期：2026-12-20　预注册：`M391_PREREG.md`（strong = ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败）
> 成本：**0 训练、0 采集**（不保存截图）；两次运行合计 ~406s；今日训练预算 **14.8/600 分钟**、采集 **7（无上限）**。

---

## 1. 结果（策略 `policy_single_head_v6_m389.pt` 127,009 参数；10 新 tasks seed 4248；relaunch fallback；392×248 输入；固定 `5` 视口）

- **首跑异常**：task1 `FailSafeException`（PyAutoGUI 鼠标移角触发）导致脚本异常退出并遗留 Inkscape pid 34032；已终止残留、设 `pyautogui.FAILSAFE=False`、launch_and_prepare 异常清理与错误覆盖修复后重跑（首跑结果作废，0 步，不计入判定）。
- **重跑结果**：`summary {n:10, success:5, restored_ok:true, resets_ok:10, remaining_pids:[], relaunches:2, total_steps:39, verdict:"fail"}`；QGIS 最小化/恢复 True，bridge 核验 canonical scale 318059.20；无 Inkscape 残留。

| task | start | target | relaunch | sel_att | steps | final | err | 成功 | 窗口 rect |
|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1 | 116 | 148 | 1 | 4 | 8 | 330 | 182 | ❌ | [130,130,996,1250] |
| 2 | 157 | 101 | 0 | 2 | 8 | 85 | 16 | ❌ | [182,142,996,1250] |
| 3 | 81 | 109 | 0 | 2 | 1 | 111 | 2 | ✅ | [234,142,996,1250] |
| 4 | 26 | 58 | 0 | 1 | 8 | −202 | 260 | ❌ | [286,142,996,1250] |
| 5 | 96 | 124 | 0 | 1 | 1 | 126 | 2 | ✅ | [338,142,996,1250] |
| 6 | 119 | 163 | 0 | 1 | 2 | 161 | 2 | ✅ | [52,52,996,1250] |
| 7 | 183 | 151 | 1 | 6 | 0 | — | — | ❌ | [104,104,996,1250]（两次选中均失败） |
| 8 | 190 | 210 | 0 | 1 | 1 | 208 | 2 | ✅ | [208,142,996,1250] |
| 9 | 99 | 87 | 0 | 2 | 8 | 83 | 4 | ❌ | [260,142,996,1250] |
| 10 | 80 | 20 | 0 | 1 | 2 | 20 | 0 | ✅ | [312,142,996,1250] |

- **根因诊断（明确）**：所有 task 的 Inkscape 文档窗都以 **996×1250 非全屏级联窗口**打开（rect 各异、级联偏移 [130,130]→[338,142] 等），而训练数据 M375/M386 与 M390 成功 live 均为全屏窗口 [-8,-8,2576,1408] 的 392×248 截图；窗口变小后页面在截图中的缩放/原点完全不同 → 模型 pred_x 偏差/越界发散（task1 116→330、task4 26→−202、task2/9 死区），且小窗口下 reset 选中更易失败（task7 relaunch 仍失败）。这是**视口/窗口几何仪器问题**，不是策略在匹配观测下的退化（M390 同策略全屏 9/10）。
- relaunch fallback 本身生效：task1 首次选中失败后 relaunch 选中成功（sel_att 4）；task7 relaunch 后仍失败。
- 0 训练/0 采集；无用户文件改动。

## 2. 边界

- live fail 5/10（窗口几何失配）；不宣称 v6 退化（M390 全屏 9/10 仍有效）；relaunch fallback 需配合固定窗口几何。

## 3. 下一步（`M392`：固定窗口几何（强制最大化/全屏）后 v6 live 复测 seed 4249；0 训练/0 采集）

- 修复：
  1. `launch_and_prepare` 找到主窗后 **强制 `ShowWindow(hwnd, SW_MAXIMIZE)`**（必要时 `MoveWindow(-8,-8,2576,1408)`）→ 等 0.35s → 刷新 rect 必须为全屏（宽≥2500、高≥1350；否则重试）→ 再置顶聚焦/空白点击/`5`/红域选中校验；
  2. 记录 `window_rect`；若窗口未达全屏要求记 `window_geometry_failed` 不进行策略；
  3. 10 新 tasks seed 4249（排除 manifests v1–v4 + M386 + seeds4242–4248 全部已有对）；同 v6 策略/输入/dose 公式；relaunch fallback 保留（最多 1 次，每次也强制最大化）；判据 strong ≥8/10 & 10/10 reset/清理 & 无残留 & QGIS canonical；partial 6–7；fail ≤5；0 训练/0 采集（不保存截图）。
- 若 strong：确认 v6 复现并记录；若仍 fail：分析是否窗口/焦点/策略问题，再决定下一步。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M391：reset relaunch live 评测 fail 5/10——Inkscape 窗口漂移为 996×1250 非全屏级联窗（训练为全屏 2560×1400），模型 pred_x 偏差/发散（task1/4 越界、task2/9 死区、task7 relaunch 后仍选中失败）；首跑 FailSafeException 已修并清理残留；relaunch fallback 生效（task1 选中成功）；QGIS canonical 核验；0 训练/0 采集；下一步 M392 强制最大化/固定全屏几何后 seed4249 复测 |
