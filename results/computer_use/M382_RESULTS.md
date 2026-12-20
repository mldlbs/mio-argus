# M382 结果：Inkscape 像素策略 v4（合并 M374 v3 + M375 v4 全屏 392×248 数据 571 样本）离线 **partial**——held-out x MAE 2.1777（v3 1.7658 未改善），dose exact 0.552 / hit±1 0.810

> 日期：2026-12-20　预注册：`M382_PREREG.md`（learnable = held-out x MAE ≤1.0 单位 且 x 头 signed dose exact ≥0.80；partial = x MAE ≤2.0 单位 或 dose hit±1 ≥0.70；fail 其他）
> 成本：**0 采集、训练 1.5 分钟**（GPU 90.37s / 总 ~97s）；今日训练预算 **9.5/600 分钟**、采集 **6（无上限）**。

---

## 1. 结果（训练池：M374 v3 全屏有效 17 tasks/28 步 + M375 v4 有效非留出 21 tasks/28 步 = **38 tasks/56 steps**；留出固定 M375 v4 task%5==0（6 tasks/10 steps）；配对目标 orig ±8/16/24/32/48 → **571 训练样本**；`PixelPolicyInkscapeV2` 129,024 参数；归一化 x/400；loss=1000·MSE+CE；lr 3e-4 余弦 400 epochs；grad clip 5；batch 32；seed 0；无合成图像增广）

| 指标 | 值 |
|---|---:|
| 训练 loss（ep1 / 50 / 100 / 200 / 300 / 400） | 32.91 → 3.094 → 2.333 → 2.209 → 2.184 → **2.176**（稳定） |
| Held-out x MAE（全部配对样本，SVG 单位） | **2.1777**（v3 1.7658；未改善） |
| Held-out x MAE（原目标子集） | **2.1910** |
| x 回归头 signed dose exact / hit±1 / MAE | 0.5524 / **0.8095** / 0.695 键（v3 exact 0.733/hit1 0.819） |
| 分类头 signed dose exact / hit±1 / MAE | 0.2095 / 0.2095 / 14.581 键（仍差） |

- **预注册判定 partial**（x MAE 2.1777>2.0 但 hit±1 0.8095≥0.70）。合并 M374 v3 全屏有效数据后留出 x MAE 未降反略升（1.7658→2.1777）、dose exact 下降（0.733→0.552）；M374 数据来自较早采集协议/视口细节可能与 M375 存在轻微分布差，或仅增加数据未降低模型偏差。**v3 仍是离线最佳（x MAE 1.7658；live 两次 strong 8/10）。**
- 记录：M374 v3 总体 verdict=fail（20/30），本步仅使用其全屏有效轨迹（17 tasks/28 steps）；脚本守卫改为要求 ≥10 全屏有效 tasks/≥15 步而非总体 verdict。
- **状态文件异常**：本周期开始检测到 `results/paper/AUTONOMY_STATE.json` 被外部覆盖为旧版 v501（2026-12-18，next M310；mtime 15:04:56），已从 HEAD（a026a97，v595）恢复后继续；本步更新为 v596。
- 保存 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_inkscape_v4.pt` + `m382_inkscape_pixel_policy_v4.json`；0 采集；训练计数 today train 9.5/600、runs 9、capability runs=13。

## 2. 边界

- 离线单留出集；0 live；0 采集；v4 不优于 v3，不宣称 live 成功；v3 两次 live strong 结论不受影响。

## 3. 下一步（`M383`：按预注册对 v4 做 live 评测——seed 4246 新任务，同 M379/M381 协议；0 训练/0 采集）

- 预注册草案：`policy_inkscape_v4.pt`（M382 partial 允许 live）；10 新 tasks seed 4246（排除 manifests + seed4242/4243/4244/4245 全部已有对）；392×248 输入、固定 `5` 视口、强化前台聚焦（HWND_TOPMOST+SwitchToThisWindow+fg 校验）、同 dose 公式；≤8 步、±2.0 容差；strong ≥8/10 & 10/10 reset/清理 & QGIS canonical（若 QGIS 运行中；否则记录 N/A 并在结束后重启核验 canonical）；partial 6–7；fail ≤5；0 训练/0 采集。
- 若 v4 live 不优于 v3：保留 v3 为 Sprint 2 策略（两次 strong 8/10），后续转向第二类别任务化（Scribus）或成本/8B 对照。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M382：Inkscape v4（合并 M374 v3+M375 v4 全屏有效 38 tasks/56 steps→571 样本；129,024 参数；lr 3e-4 余弦 400ep；GPU 90.37s）离线 partial——x MAE 2.1777（v3 1.7658 未改善）、dose exact 0.552/hit±1 0.810；记录状态文件被外部覆盖为旧版 v501 已从 HEAD 恢复；0 采集；下一步 M383 live v4 seed4246 |
