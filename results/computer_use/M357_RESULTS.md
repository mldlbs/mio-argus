# M357 结果：真实多 extent 广角采集 **collected-ok 20/20**（4 extents×5 zooms、全部有效截图、4/4 恢复 canonical）

> 日期：2026-12-20（新预算日，采集 1/2）　预注册：`M357_PREREG.md`（collected-ok = ≥18/20 有效且 4/4 extent 恢复）
> 成本：**0 训练、1 次采集（今日 1/2）**；live ~30s；今日训练预算 **0/600 分钟**。

---

## 1. 结果（QGIS pid 7508；canonical 基线 318,059.20；20 张画布 PNG 1956×1241 → `artifacts/computer_use/m5v/sprint_multi_extent/` + `manifest.json`）

| Extent（center，base span） | 5 zoom 档（abs factor / actual scale） | 有效截图 | 恢复 canonical |
|---|---|---:|---:|
| E1 canonical 中心，1.35× | z0.75→1.013/322,035；0.82→1.107/352,092；0.88→1.188/377,855；0.94→1.269/403,618；1.00→1.350/429,380 | 5/5 | ✅ rel 0 |
| E2 +0.8lon，1.30× | 0.975/310,108；1.066/339,051；1.144/363,860；1.222/388,669；1.300/413,477 | 5/5 | ✅ rel 0 |
| E3 −0.6lon，1.25× | 0.938/298,181；1.025/326,011；1.100/349,865；1.175/373,720；1.250/397,574 | 5/5 | ✅ rel 0 |
| E4 +0.4lon/+0.3lat，1.20×（**留出 extent**） | 0.900/284,542；0.984/311,099；1.056/333,863；1.128/356,626；1.200/379,389（actual vs exp rel 0.006） | 5/5 | ✅ rel 0 |

- **判定 collected-ok**：20/20 有效（std_gray 34.2–40.9，量化颜色 ~119–123）、实际 scale 与期望 rel_err 0.0000（E4 因中心/投影 0.0060，已记录 actual_scale/log_scale）、4/4 extent 后 canonical 恢复精确（rel 0.0、extent diff 0.0）。
- 覆盖真实广角 scale 范围：log_scale（vs canonical base）从 E1 0.09→0.300、E2 −0.025→0.262、E3 −0.065→0.223、E4 −0.108→0.182（含 >1.0 广角，补足 M354 根因缺口）；manifest 含 box/expected/actual/log_scale/png。
- 0 训练；采集 1/2（新日）；未点 UI 控件/未输入/未写用户文件；QGIS 恢复 canonical 基线。

## 2. 边界

- 20 张图覆盖 4 个中心/广角 base（每 5 zoom）；E4 留作 M358 离线验证（不参与训练）；未训练策略；不主张跨 extent 已解决。

## 3. 下一步（`M358`：像素策略 v4 离线训练——canonical 24 tasks/42 步 + E1–E3 多 extent 15 图×5 target factors=75 → 117 样本；留出 canonical 12 步 + E4 5 图×5=25 组合验证）

- 预注册已写（`M358_PREREG.md`）；写脚本训练 v4（127,984 参数，epoch 120，无合成增广，只用真实图；log 回归 + 15 类 dose 头）；评测 canonical held-out log MAE/dose/代理闭环 + E4 log MAE/E4 dose hit±2（25 组合）；判据 learnable = canonical log MAE ≤0.10 且 E4 log MAE ≤0.10 且 E4 log-head hit±2 ≥0.70；partial = E4 log MAE ≤0.15 或 hit±2 ≥0.40；fail 其他；0 采集、训练计 1.0 分钟；保存 `policy_v4.pt`+JSON；随后 M359 live 评测（新目标/留出 extent）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M357：真实多 extent 广角采集 collected-ok（E1–E4 各 5 档=20/20 有效，log range −0.108..0.300；4/4 恢复 canonical；今日采集 1/2、0 训练）；下一步 M358 训练 v4（混合 canonical + E1–E3，留出 E4） |
