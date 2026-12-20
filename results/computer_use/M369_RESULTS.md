# M369 结果：Sprint 2 Inkscape 对象位置任务真实轨迹采集 **collected-ok**——29/30 有效轨迹、45 步、45 张 196×124 PNG；`all_dx_exact=true`、重置 30/30、0 残留

> 日期：2026-12-20　预注册：`M369_PREREG.md`（collected-ok = ≥27/30 有效轨迹 且所有步 |dx−2d|≤0.01 且重置 30/30 且无残留 pid 且 QGIS canonical）
> 成本：**1 次采集会话（用户批准放开采集上限后执行；collect 计数 2→3）、0 训练**；live ~5 分钟；今日训练预算 **5.0/600 分钟**。

---

## 1. 结果（Scribus/Inkscape 隔离：30 tasks seed 0；每 task 新临时 SVG `probe_rect x=start_x`；最大红连通域点击选中 → oracle ≤8 步方向键 → Ctrl+S → SVG `rect@x`）

| 指标 | 结果 |
|---|---|
| 有效轨迹 | **29/30**（task 01 `red_component_not_found`：首启 Inkscape 窗口未及时定位红连通域，0 步，记录为无效；task 02–30 全部有效） |
| 总步数 / 截图 | **45 steps**，每步前态窗口截图缩 196×124 RGB = **45 PNG**（166,661 B） |
| 每步动作精确性 | **all_dx_exact=true**：所有步实测 Δx = ±2.0×d（误差 ≤0.01；2.0 SVG 单位/键） |
| 终局成功率 | 29/29 有效轨迹终局 \|x−target_x\|=0.0（err 0.0000–0.0000；均 ≤2.0 容差） |
| 起点重置 | **30/30**（新 SVG rect@x=start_x 精确） |
| 清理 / QGIS | 每 task 仅清理本次 Inkscape pid+子进程，remaining_pids=[]；测试期间最小化 QGIS pid 7508，结束恢复；bridge 核对 scale **318059.20** / canonical extent 未变；无 Inkscape 残留 |
| **判定** | **collected-ok** |

- 数据产物：`artifacts/computer_use/m5v/sprint2_inkscape_arrow/manifest.json`（30 tasks、45 steps、png 相对路径、x_before/x_after/action_dir/action_d/expected_dx/dx_actual/dx_exact、summary）+ 45 张 PNG；`results/computer_use/m369_inkscape_object_position_collection.json`。
- 用户 2026-12-20 指示“放开吧”→ 已更新 `docs/AUTONOMY.md` §4 v1.8：采集会话每日上限改为不限（`collect_cap=null`），其余预算/闸门不变；随后执行本次采集（计数仍记录 3）。

## 2. 边界

- 仅 Inkscape 单个任务族（对象水平位置，x∈[6,214]）；1/30 因首启定位失败无效（不重采，≥27 阈值通过）；0 训练；未宣称策略/任务 live 成功。

## 3. 下一步（`M370`：Inkscape 像素策略 v1 离线训练）

- 用 `m370_train_inkscape_pixel_policy.py`（已预注册/编译）：读 M369 manifest（verdict collected-ok）；按 task 留出 `task_idx%5==0`（6 tasks 验证，24 tasks 训练）；每步图像 196×124 + target_x 配对（原目标及 x_before±16/±32 ∈[6,214]）；`PixelPolicyInkscapeV1` 129,024 参数（x 回归 + 31 类有符号 dose）；seed 0、Adam 1e-3、epochs 120、batch 32、GPU；learnable = held-out x MAE ≤2.0 SVG 单位且 x 头 signed dose exact ≥0.80；partial = x MAE ≤6.0 或 dose hit±1 ≥0.70；fail 其他；计 1.0 训练分钟、0 采集；保存 `policy_inkscape_v1.pt` + JSON。
- 若 learnable/partial → 执行已备 `M371` live 像素-only 闭环评测（10 新任务、≤8 步、±2.0 容差、strong ≥8/10）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M369：放开采集上限后执行，collected-ok（29/30 有效、45 步/45 PNG 196×124、all_dx_exact、重置 30/30、0 残留、QGIS canonical）；1 次采集（计数 3）、0 训练；下一步 M370 训练 |
