# M377 结果：Inkscape 像素策略 v3（归一化 x/400 + 密集目标配对 + lr 3e-4 余弦 400 epochs）离线 **partial**——held-out x MAE 1.7658 SVG 单位；x 头 dose exact 0.733 / hit±1 0.819 / MAE 0.448 键

> 日期：2026-12-20　预注册：`M377_PREREG.md`（learnable = held-out x MAE ≤1.0 单位 且 x 头 signed dose exact ≥0.80；partial = x MAE ≤2.0 单位 或 dose hit±1 ≥0.70；fail 其他）
> 成本：**0 采集、训练 1.0 分钟**（GPU 41.97s / 总 ~48s）；今日训练预算 **8.0/600 分钟**、采集 **6（无上限）**。

---

## 1. 结果（M375 v4 数据：train 21 tasks/28 steps，val 6 tasks/10 steps；配对目标 orig + ±8/16/24/32/48 → **285 训练样本**；`PixelPolicyInkscapeV2` 129,024 参数；392×248 RGB；x 目标 x/400；loss=1000·MSE(x_norm)+CE；Adam 3e-4 余弦 400 epochs；grad clip 5；batch 32；seed 0；无合成图像增广）

| 指标 | 值 |
|---|---:|
| 训练 loss（ep1 / 50 / 100 / 200 / 300 / 400） | 45.60 → 2.366 → 2.294 → 2.226 → 2.211 → **2.204**（稳定收敛） |
| Held-out x MAE（全部配对样本，SVG 单位） | **1.7658**（v1 2.4835、v2 9.8611 明显改善） |
| Held-out x MAE（原目标子集） | **1.7640** |
| x 回归头 signed dose exact / hit±1 / MAE | **0.7333** / **0.8190** / **0.448** 键 |
| 分类头 signed dose exact / hit±1 / MAE | 0.2381 / 0.2381 / 13.229 键（仍差，未使用） |

- **预注册判定 partial**：训练稳定、留出 x MAE 1.7658（≤2.0 且 hit±1 0.819≥0.70），但未达 learnable（x MAE ≤1.0 且 exact ≥0.80）；平均误差 0.88 键，仍略高于 ±1 键死区；分类头仍不可用（x 头回归公式可用）。
- 保存 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_inkscape_v3.pt`（arch PixelPolicyInkscapeV2, x_norm=400, version inkscape_v3）+ `m377_inkscape_pixel_policy_v3.json`；0 采集；训练计数 today train 8.0/600、runs 8、capability runs=12。

## 2. 边界

- 离线单留出 task 划分；0 live；0 采集；不宣称 Inkscape live 成功。

## 3. 下一步（`M378`：Inkscape 像素策略 v3 live 像素-only 闭环评测——392×248 输入、固定 `5` 视口、10 新任务；0 训练/0 采集）

- 预注册草案：
  - 策略 `policy_inkscape_v3.pt`（x_head 输出 ×400 = pred_x）；M377 verdict partial 允许 live；
  - 10 新 tasks（seed 4243；排除 M369/M371/M373/M374/M375 全部已有对）；
  - 每 task：新临时 SVG；最小化 QGIS；启动 Inkscape；**等待屏内主窗 ≥900×600**；置前 + 点击左侧空白画布 + 按 `5`（Zoom Page）+ 等 0.65s；中心裁剪红域（≥15,000）点击选中 rect（特权 reset，像素定位）；选中校验 Right1+Ctrl+S（+2）→ Left1+Ctrl+S 回起点；鼠标移开；≤8 步：截窗→392×248 RGB + target_x/400 → 模型 pred_norm×400=pred_x → `dose=clamp(round((target_x−pred_x)/2),−15,15)` → 方向键 |dose| 次 → Ctrl+S 等 0.9s → 外部解析 SVG `rect@x`（不喂策略）→ |x−target_x|≤2.0 成功停；每 task 清理本次 pid；结束恢复 QGIS 并核对 canonical；
  - 判定：**strong ≥8/10 成功且 10/10 reset/清理恢复且无残留且 QGIS canonical；partial 6–7/10；fail ≤5/10 或恢复失败**；0 训练/0 采集（不保存截图）。
- 若 strong：Sprint 2 首个非地图/非 Electron 像素策略 live 成功（更新 GOAL_MILESTONES/M5 report）；若 partial/fail：分析误差并考虑 x 估计精度提升/闭环控制修正（如最小剂量防死区）或增加 v4 数据。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M377：Inkscape 像素策略 v3（归一化 x/400、285 样本、129,024 参数、lr 3e-4 余弦 400 epochs、grad clip 5、GPU 41.97s）离线 partial——held-out x MAE 1.7658（orig 1.764）、x 头 dose exact 0.733/hit±1 0.819/MAE 0.448；分类头仍差；0 采集；下一步 M378 live 评测 |
