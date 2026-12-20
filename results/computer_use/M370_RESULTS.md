# M370 结果：Sprint 2 Inkscape 像素策略 v1 离线 **partial**——held-out x MAE 2.48 SVG 单位（orig 2.65），x 头 signed dose exact 0.442 / hit±1 0.861 / MAE 0.791 键；分类头差（hit 0.279）

> 日期：2026-12-20　预注册：`M370_PREREG.md`（learnable = held-out x MAE ≤2.0 单位 且 x 头 signed dose exact ≥0.80；partial = x MAE ≤6.0 或 dose hit±1 ≥0.70；fail 其他）
> 成本：**0 采集、训练 1.0 分钟**（GPU 4.27s / 总 ~10s）；今日训练预算 **6.0/600 分钟**、采集 **3（无上限，collect_cap=null）**。

---

## 1. 结果（M369 数据：train 36 steps / val 9 steps（task_idx%5==0 留出 6 tasks）；每步配对 1+4 目标 → 174 训练样本；`PixelPolicyInkscapeV1` **129,024 参数**；epochs 120；batch 32；seed 0；无合成图像增广）

| 验证集（held-out 6 tasks） | 值 |
|---|---:|
| x MAE（全部配对样本，SVG 单位） | **2.4835**（≈1.24 键） |
| x MAE（原目标子集） | **2.6477** |
| x 回归头 signed dose exact hit | **0.4419** |
| x 回归头 signed dose hit±1 / MAE | **0.8605** / **0.791** 键 |
| 分类头 signed dose exact / hit±1 / MAE | 0.2791 / 0.2791 / 13.372 键（明显欠佳） |

- **预注册判定 partial**：x MAE 2.48 略高于 learnable 阈值 2.0，但 ≤6.0 且 x 头 hit±1 0.861 ≥0.70；训练 loss 14118→34.2（x MSE 单位尺度主导早段）；分类头未学到有符号剂量（MAE 13.4），后续若需要可去掉分类头/改损失权重。
- 保存 `artifacts/computer_use/m5v/sprint2_inkscape_arrow/policy_inkscape_v1.pt` + `results/computer_use/m370_inkscape_pixel_policy_v1.json`；0 采集；训练计数 today train 6.0/600、runs 6、capability runs=10（按当前状态计数规则）。

## 2. 边界

- 离线 held-out task 指标；模型只在 Inkscape 196×124 窗口截图+target_x/400；未 live；不宣称跨应用/成本；0 采集。

## 3. 下一步（`M371`：Inkscape 像素策略 v1 live 像素-only 闭环评测（脚本已备））

- 执行 `experiments/computer_use/m371_inkscape_pixel_policy_live_eval.py`：10 个新任务（seed 4242；与 M369 manifest 无重叠）；每 task 新临时 SVG；最小化 QGIS 保前台；初始特权像素点击选中 rect（reset）；策略每步只收 196×124 截图 + target_x/400 → x_hat → `dose=clamp(round((target_x−x_hat)/2),−15,15)` → 方向键 |dose| 次 → Ctrl+S 等 0.9s → 外部解析 SVG `rect@x`（不喂策略）→ |x−target_x|≤2.0 成功停；≤8 步；每 task 仅清理本次 pid；结束恢复 QGIS 并核对 canonical。
- 判定：**strong ≥8/10 成功且 10/10 起点/清理恢复且无残留且 QGIS canonical；partial 6–7/10；fail ≤5/10 或恢复失败**；0 训练/0 采集（不保存截图）。
- 若 strong：Sprint 2 首个非地图/非 Electron 像素策略 live 成功；随后更新 GOAL_MILESTONES/M5 report；若 partial/fail：记录误差/步数，考虑收紧 x 回归损失或加入多步轨迹闭环训练（新一轮预注册）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M370：Inkscape 像素策略 v1（129,024 参数，174 训练样本，120 epochs，GPU 4.27s）离线 partial——held-out x MAE 2.4835（orig 2.6477），x 头 dose exact 0.442/hit±1 0.861/MAE 0.791，分类头差；0 采集；下一步 M371 live 评测 |
