# M358 结果：像素策略 v4（canonical + E1–E3 真实多 extent 数据）离线——canonical 极佳但留出 E4 **fail_no_signal**（log MAE 0.2748；log 头 hit±2 0.16；cls 头 hit±2 0.72）

> 日期：2026-12-20　预注册：`M358_PREREG.md`（learnable = canonical log MAE ≤0.10 且 E4 log MAE ≤0.10 且 E4 log 头 hit±2 ≥0.70；partial = E4 log MAE ≤0.15 或 hit±2 ≥0.40；fail 其他）
> 成本：**0 采集、训练 1.0 分钟**（GPU 2.16s / 总 ~8s）；今日训练预算 **1.0/600 分钟**、采集 **1/2**。

---

## 1. 结果（训练 117 样本 = canonical 42 步 + E1–E3 15 张真实多 extent 图×5 目标 factor；127,984 参数；120 epochs；无合成增广）

| 验证集 | log-scale MAE | log 头 dose MAE / hit±2 | 分类头 dose MAE / hit±2 |
|---|---:|---|---|
| Canonical held-out（6 tasks/12 步真实） | **0.00343** | 0.333 / **1.0** | 2.583 / 0.75 |
| **留出 extent E4**（5 图×5 factor=25 组合） | **0.27482** | 10.72 / **0.16** | 3.0 / **0.72** |

- **预注册判定 fail_no_signal**：canonical 极佳（log MAE 0.0034、dose hit±2 1.0），但留出 E4（+0.4lon/+0.3lat，广角 1.2×）log 头 MAE 0.275、hit±2 0.16 → 跨未见地理视野仍失败；分类头 hit±2 0.72 但 log 头差（分类头对多目标 factor 仅在有限离散 dose 上近似）。
- **解读**：训练仅 E1–E3 三个广角中心（且 E1/E2/E3 与之前 live C/D 中心重合！），无法外推到留出 E4 的新中心（特别纬度偏移）；需要**更多样的真实中心/广角截图**才能学 geography-invariant scale 估计；单靠 4 个中心不足。
- 保存 `policy_v4.pt` + `m358_pixel_policy_v4.json`；0 采集；训练计数 train 1.0/600、runs 1、capability tracking runs=5。

## 2. 边界

- 留出 E4 为离线 5 图×25 组合；E1–E3 与早期 C/D 中心重合（后续 live 评测需用未训练新 extent，避免污染）；v4 不宣称跨 extent 成立；0 采集。

## 3. 下一步（`M359`：第二次采集会话（今日 1/2→2/2）——8 个新中心/广角 extent ×5 zooms=40 张真实截图，提升地理多样性）

- 写 M359 预注册（新采集 1 次，今日达 2/2）：
  - 8 个新 extent E5–E12（不同 lon/lat 中心，base span 1.0–1.35），各 5 zoom 档（0.75/0.82/0.88/0.94/1.00）→ 40 张画布 PNG；存 `artifacts/computer_use/m5v/sprint_multi_extent2/`+manifest；要求 ≥36/40 有效、restore 8/8 精确；0 训练；
  - 采集后 M360：用 canonical 42 + M357 E1–E3 15 图×5 target + M359 新 8 extents（留出 E4 与 1 个新 extent 作为 held-out）训练 v5（真实数据，不合成增广），检验留出 extent log MAE/hit±2。
- 0 训练本步；采集后恢复 canonical。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M358：v4 离线 fail_no_signal（canonical log MAE 0.0034/命中 1.0；留出 E4 log MAE 0.2748/log 头 hit 0.16，cls 0.72）；0 采集、1.0 训练分钟；下一步 M359 采集 8 新中心×5=40 张真实截图增加地理多样性 |
