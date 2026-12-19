# M360 结果：像素策略 v5（11 个真实多 extent 中心、292 样本）离线 **partial**——留出 E4 大幅改善（log MAE 0.0614、hit±2 0.76），但 canonical 回归（0.1166）且 E12 仍差（0.3693、hit±2 0.04）

> 日期：2026-12-20　预注册：`M360_PREREG.md`（learnable = canonical log MAE ≤0.10 且 E4/E12 log MAE ≤0.10 且两者 log 头 hit±2 ≥0.70；partial = E4/E12 log MAE ≤0.15 或任一 hit±2 ≥0.40；fail 其他）
> 成本：**0 采集、训练 1.0 分钟**（GPU 5.03s / 总 ~10s）；今日训练预算 **2.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（训练 292 样本 = canonical 42 步 + E1–E3 15 图×5 + E5–E11 35 图×5；127,984 参数；120 epochs；无合成增广）

| 验证集 | log-scale MAE | log 头 dose MAE / hit±2 | 分类头 dose hit±2 |
|---|---:|---|---:|
| Canonical val（12 步） | 0.11656（v4 0.00343） | 6.917 / 0.1667 | 0.75 |
| **留出 E4**（25 组合） | **0.06136**（v4 0.27482） | 1.76 / **0.76** | 0.72 |
| **留出 E12**（25 组合） | **0.36933** | 11.8 / 0.04 | 0.40 |

- **预注册判定 partial**：E4 log MAE 0.0614 与 hit±2 0.76 明显改善（v4 0.275/0.16）→ 更多真实中心的训练帮助了 E4 留出外推；但未达 learnable：canonical log MAE 0.1166 >0.10（回归）、E12 log MAE 0.3693（E12 为纬度 −1.25、base1.35 的极端中心，训练集中无相近中心）。
- 结论：**真实多 extent 数据确实改进了留出 extent 泛化（E4 从 fail→hit 0.76）**，但 292 样本对 12 中心仍偏少且分布不均；canonical 与 E12 出现 trade-off。
- 保存 `policy_v5.pt` + `m360_pixel_policy_v5.json`；0 采集；训练计数 today train 2.0/600、runs 2、capability runs=6。

## 2. 边界

- 离线 3 验证集（canonical 12 步、E4/E12 各 25 组合）；E12 失败、canonical 回归；未 live 验证；0 采集；不宣称跨 extent 已成立。

## 3. 下一步（`M361`：像素策略 v5 live 像素-only 闭环评测——留出 extent **E4** 起始视野 ×5 targets=10 tasks；0 训练/0 采集）

- 写 M361 预注册：在 QGIS pid 7508 上设起始 extent = E4 的 base 视野（center 116.8625,40.5503, base span 1.20 → box [114.1926,39.5098,119.5324,41.5908]，初始 factor≈1.20，实际 scale 由 bridge 读；初始 scale > targets 0.78–0.97 全部正向 zoom-in 可达）；5 targets×2=10 tasks；策略 `policy_v5.pt` log 头仅截图+factor；≤8 步像素-only 闭环 ±3%；每 task 恢复 canonical 基线并核对；判据 strong ≥8/10 & restored 10/10、partial 6–7、fail ≤5；对比之前 v3 在 C/D 6/10。
- 若 live strong：真实留出 extent 跨视野泛化成立（QGIS 画布）；随后 Sprint2 移植到非地图/Electron 应用；若 fail：记录实际，下一轮等采集额度（今日已满）或改模型/平衡 canonical。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M360：像素策略 v5（11 中心 292 样本）离线 partial——E4 留出 log MAE 0.0614/hit±2 0.76（v4 0.275/0.16 大幅改善），canonical 回归 0.1166，E12 仍差 0.3693；训练 1.0 分钟、0 采集；下一步 M361 live 在留出 E4 起始视野评测 10 tasks |
