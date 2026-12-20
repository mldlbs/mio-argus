# M392 结果：强制全屏后 v6 live 复测 **fail 3/10**——`focus_window` 的 `SW_RESTORE` 在选中阶段把已最大化窗口还原为 996×1250，实际策略截图仍是小窗（窗口几何仍未固定）

> 日期：2026-12-20　预注册：`M392_PREREG.md`（strong = ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败）
> 成本：**0 训练、0 采集**（不保存截图）；live **254.9s**；今日训练预算 **14.8/600 分钟**、采集 **7（无上限）**。

---

## 1. 结果（策略 `policy_single_head_v6_m389.pt` 127,009 参数；10 新 tasks seed 4249；强制全屏；relaunch fallback；392×248 输入）

`summary {n:10, success:3, restored_ok:true, resets_ok:10, remaining_pids:[], relaunches:1, total_steps:54, verdict:"fail"}`；QGIS 最小化/恢复 True、bridge canonical scale 318059.20 核验；无 Inkscape 残留。

| task | start | target | steps | final | err | 成功 | 备注 |
|---:|---:|---:|---:|---:|---:|---|---|
| 1 | 61 | 93 | 8 | 79 | 14 | ❌ | pred_x 86.2（实际61）→dose+3→79，随后 pred≈92.6 target93 →dose0 死区 4 步 |
| 2 | 94 | 146 | 8 | 138 | 8 | ❌ | pred_x 105.4→dose+15→124→138，pred 145.6→dose0 死区 |
| 3 | 157 | 181 | 8 | 157 | 24 | ❌ | pred_x 190.5→dose−5，但 8 步 x 始终 157（按键无效，选中/焦点异常） |
| 4 | 171 | 183 | 8 | 213 | 30 | ❌ | pred_x 148.7→dose+15→201→213，pred 182.2→dose0 |
| 5 | 136 | 196 | 2 | 196 | 0 | ✅ | — |
| 6 | 130 | 190 | 2 | 190 | 0 | ✅ | — |
| 7 | 140 | 196 | 2 | 198 | 2 | ✅ | — |
| 8 | 57 | 113 | 8 | 103 | 10 | ❌ | pred 86.2→+13→83→103，pred 113.7→dose0 |
| 9 | 179 | 163 | 8 | 91 | 72 | ❌ | pred 197.1→−15→149→119→91，随后按键无效/继续左偏 |
| 10 | 113 | 125 | 0 | — | — | ❌ | relaunch=1，两次均 selection_failed |

- **根因定位（代码级）**：`launch_and_prepare` 中 `ensure_fullscreen` 先 `SW_MAXIMIZE` 得到 rect [-8,-8,2576,1408] 并记录；但随后 `select_rect` 每次调用 `focus_window()`，其中 **`ShowWindow(hwnd, SW_RESTORE)` 把已最大化窗口还原回 996×1250 普通窗**（未重新校验/最大化）；策略循环仍用记录的“全屏”`win["rect"]` 截屏（实际窗口是小窗/含桌面区域），与训练全屏视口不一致 → pred_x 偏差/死区；选中阶段坐标与实际窗口不一致也造成 task3/9 按键无效、task10 选中失败。
- 0 训练/0 采集；无用户文件改动。

## 2. 边界

- live fail 3/10（窗口几何仍未真正固定，根因已定位到 focus_window SW_RESTORE）；不宣称 v6 退化（M390 全屏 9/10 仍有效）；relaunch fallback 保留。

## 3. 下一步（`M393`：修复 focus_window 不再 SW_RESTORE + 选中后再次强制/校验全屏，v6 live 复测 seed 4250；0 训练/0 采集）

- 修复：
  1. 本地 `focus_window_no_restore(hwnd)`：仅 `SetWindowPos(HWND_TOPMOST)` + `SetForegroundWindow` + ctypes `SwitchToThisWindow` + 标题栏点击 + fg 校验，**不调用 ShowWindow(SW_RESTORE)**；
  2. `launch_and_prepare` 先 `ensure_fullscreen` → focus_no_restore → 空白点击+`5` → 再次 `ensure_fullscreen`；
  3. `select_rect` 内重试聚焦改用 focus_no_restore；**选中校验通过后、策略循环前再调用 `ensure_fullscreen` 并记录 `policy_window_rect`，校验可见区 ≥2500×1350，否则该 task 记 `window_geometry_failed`**；策略循环内每次截图前不再改变窗口；记录实际 rect；
  4. 10 新 tasks seed 4250（排除 manifests v1–v4 + M386 + seeds4242–4249）；同 v6 策略/输入/dose 公式；relaunch fallback 最多 1 次；判据 strong ≥8/10 & 10/10 reset/清理 & 无残留 & QGIS canonical；partial 6–7；fail ≤5；0 训练/0 采集。
- 若 strong：确认 v6 复现并记录；若仍 fail：继续诊断（例如实际截图与训练截图对比/DPI/页面缩放）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M392：强制全屏 v6 live fail 3/10——ensure_fullscreen 记录全屏但 focus_window 的 SW_RESTORE 将窗口还原为 996×1250，策略截屏仍小窗；pred_x 偏差/死区、task3/9 按键无效、task10 relaunch 后选中失败；QGIS canonical；0 训练/0 采集；下一步 M393 focus_no_restore + 选中后强制全屏校验，seed4250 |
