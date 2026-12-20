# M384 结果：Sprint 3B Near-Target 覆盖修复 **3b-ok**——v4 真实截图不变，配对数 390→652，near-target 266 对，zero/±1/±2/±3 各 38 样本全覆盖

> 日期：2026-12-20（用户修正后的 Sprint 3 顺序 3B→3C→3D→3E；本步 3B 离线扩展+审计）　预注册：`M384_PREREG.md`（3b-ok = v4 near-target 剂量 {0,±1,±2,±3} 均>0 且 oracle 不匹配=0 且图像不变/合成=0 且 task 隔离通过）
> 成本：**0 训练、0 采集**（0 合成图像）；审计 ~1s；今日训练预算 **9.5/600 分钟**、采集 **6（无上限）**。

---

## 1. 结果（不重采、不合成：在现有真实截图上扩展目标标量；原配对 orig + x_before±{8,16,24,32,48} 保留，新增 near Δx∈{−6,−4,−2,0,2,4,6}；标签严格按 Oracle 公式 `clamp(round((target_x−x_before)/2),−15,15)`）

| 数据集 | 独立截图（step） | 原配对数 | 扩展后配对数 | near-target 对数 | 每截图目标数 min/med/max | 越界跳过 | 图像/标签 |
|---|---:|---:|---:|---:|---|---:|---|
| **v4 M375** | **38** | 390 | **652** | **266** | **15 / 17 / 18** | 19 | 无新图/损坏 0；oracle 不匹配 0；orig 动作不匹配 0；shot 内重复目标 0 |
| v3 M374 全屏 | 28 | 286 | 480 | 196 | 14 / 17 / 18 | 18 | 同上（0 不匹配/0 重复） |

- **v4 near-target 剂量覆盖**（要求全部 >0）：**0:38、+1:38、−1:38、+2:38、−2:38、+3:38、−3:38**（每张独立截图都覆盖完整 near 区间）；zero-dose 总数 38；饱和 |15| 仍 147（保留大范围控制样本）。
- **边界/舍入探针（奇 Δx，仅记录不进训练，保持 live 偶 Δx 协议）**：Δx=−7..−1,1..7 → round-half-to-even 结果（如 ±1→0、±3→±2、±5→±2、±7→±4）已记入 JSON。
- **独立性报告**：v4 独立视觉状态 = **38 张截图**；扩展配对样本 = **652**（不是 652 张图）；每截图 15–18 个目标。v3 全屏 28 张/480 对。
- **task 隔离**：v4 train/val 任务对重叠 0；v3 全屏 vs v4 留出重叠 0；v3 全屏 vs v4 训练重叠 0；跨数据集重复对 0。
- **质量门禁**：`near_target_dose_classes_all_present=true`、`oracle_mismatches=0`、`orig_action_mismatches=0`、`images_unchanged_no_new_png=true`、`task_isolation_zero_overlap=true`、`image_integrity_ok=true` → **3b-ok**。
- 产物：`results/computer_use/m384_near_target_expansion.json`；扩展配对明细 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/near_target_pairs_m384.json`（v4 38 steps/652 pairs + v3 全屏 28 steps/480 pairs；0 训练/0 采集）。

## 2. 边界

- 仅目标标量扩展；图像完全不变（无合成/无新采集）；未训练模型；near-target 覆盖与标签一致性已通过，模型效果留待 3C 消融。

## 3. 下一步（`M385`：Sprint 3C 单头 vs 双头消融——固定 M375 留出集，使用 M384 扩展 near-target 目标配对；0 采集）

- 预注册草案（0 采集、训练 2 次共 ≤2.0 训练分钟）：
  - 数据：M375 v4 真实截图；目标配对用 M384 扩展集（old+near）；训练 21 tasks/28 steps（`task%5!=0`），固定留出 6 tasks/10 steps（`task%5==0`）；
  - 模型 A（dual-head）：`PixelPolicyInkscapeV2`（129,024 参数；x 头 + 31 类 dose 头；loss=1000·MSE(x_norm)+CE）；模型 B（single-head）：同 CNN + FC64 仅 x 头（**127,009 参数**；loss=1000·MSE(x_norm)）；两者 seed 0、lr 3e-4 余弦 400 epochs、batch 32、grad clip 5、GPU；
  - 评测固定 M375 留出集扩展目标配对（每步 old+near）：x MAE 单位；x 公式 dose exact/hit±1；**near_target_exact**（|Δx|≤6 子集 exact）；**no_op_precision**（预测 dose=0 中 true_dose=0 比例）与 no-op recall；同时报告逐配对样本、逐截图、逐 task、距离区间分桶（0,1-2,3-6,7-16,17-32,33-48）指标；
  - 判据：**3c-ok = 两模型同数据训练并在固定留出集产出完整对比表（含 near_target_exact/no_op_precision/逐截图/task/距离分桶）**；比较结论：若 single-head x MAE ≤ dual-head 且 near_target_exact ≥ dual-head → single-head 优先；否则 dual-head；**不宣称 live 成功**（3E 单独验证）。
- 若 3c-ok：M386 Sprint 3D 采集动作前后截图状态转移数据（P2）；M387 Sprint 3E live 闭环验证（单独报告）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M384：Sprint 3B near-target 目标扩展 3b-ok——v4 38 真实截图不变，390→652 配对（near 266），zero/±1/±2/±3 各 38 全覆盖；v3 全屏 28 截图 286→480 配对；oracle 0 不匹配、隔离 0 重叠、无合成图像；0 训练/0 采集；下一步 M385 单/双头消融 |
