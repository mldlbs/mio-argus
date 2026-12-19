# M356 结果：像素策略 v3 在 C/D 偏移+广角 extents live **partial 6/10**（C 3/5、D 3/5；10/10 恢复）——pred_log 有所改善但仍有地理相关偏差

> 日期：2026-12-19　预注册：`M356_PREREG.md`（strong ≥8/10 & 10/10 恢复；partial 6–7；fail ≤5）
> 成本：**0 训练、0 采集**（live 评测，不保存截图）；live ~1 分钟；今日训练预算 **8.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（QGIS pid 7508；canonical 基线 318,059.20；策略 `policy_v3.pt` log 头，仅截图+factor）

| 起始 extent | 初始 scale（真 log） | v3 成功 | 失败项 final err | restored |
|---|---:|---:|---|---|
| C 偏移+0.8 lon，广角 1.3× | 413,477.8（0.2624） | **3/5** | f0.88 err 0.3931、f0.97 0.3333（8 步） | 5/5 |
| D 偏移−0.6 lon，广角 1.25× | 397,588.4（0.2232） | **3/5** | f0.82 err 0.4059、f0.92 0.4458（8 步） | 5/5 |
| 合计 | — | **6/10**（mean steps 3.67） | — | **10/10** |

- **预注册判定 partial 6/10**（与 v1 6/10 持平、v2 5/10 略好，未达 strong）；10/10 恢复 canonical。
- **预测诊断**：v3 扩增广后首步 pred_log 在 C ≈0.234–0.237（真 0.2624，err −0.025~−0.029，**比 v2 的 0.08 明显改善**）→ C 成功 3/5；但 D pred_log ≈0.130–0.132（真 0.2232，err **−0.091~−0.093 ≈11 单位**，仍严重偏低）→ D 3/5 且失败误差大。说明**同一模型对不同地理视野的尺度估计偏差随内容变化**（合成边缘填充增广无法模拟真实不同地图内容/标签密度），必须用**真实多 extent 广角数据**训练才能解决。
- 合成增广路线到此（v1 M350 canonical 10/10；M352 C/D 6/10；v2 M354 5/10；v3 M356 6/10）——停止继续合成增广同路线；次日（2026-12-20）采集额度重置后采真实多 extent 数据。
- 0 训练/0 采集；无截图保存；QGIS 恢复 canonical（10/10）。

## 2. 边界

- 跨 extent 泛化仍未成立（6/10 partial）；C 接近但 D 偏差大（pred_log err ~0.09）；仅 QGIS 画布/10 tasks/2 extents；0 训练/0 采集。

## 3. 下一步（`M357`：**真实多 extent 广角训练数据采集**；仅当采集额度允许时执行——今日 2/2 已满，等 2026-12-20 重置）

- 写 M357 预注册与脚本（先准备；执行前检查 `budget.date` 与 `collect_sessions_today<2`；若今日额度已满则只准备/延期，不采集）：
  - 计划 1 次采集会话（0 训练，≤20 分钟）：在 QGIS pid 7508 上用 bridge `set_extent` 遍历 **4 个不同中心/广角 extent × 5 个缩放档（含广角 factor 1.30/1.25/1.05 与 canonical 0.75/0.85 等，log-scale 覆盖 ≈ −0.29 到 +0.34）**，每档截图画布保存 PNG+标签到 `artifacts/computer_use/m5v/sprint_multi_extent/`（总计约 4×5=20 张；避免与 canonical 54 重复）并恢复 canonical；
  - 数据划分：**按 extent 留出**（如 3 个 extent 训练、1 个 extent held-out）；之后 M358 训练 v4 并 live 在 held-out 新 extent 上评测（≤8 步 ±3%，目标 ≥8/10）；
  - 判据：采集 20 张 PNG 有效（std≥5）、标签 scale 对应、baseline 恢复 4/4；0 训练。
- M358 训练 v4（混合 canonical 54 + multi-extent 20），M359 live 在 held-out extent/targets 评测；若达到 ≥8/10 strong，再把这套像素策略管线移植非地图/Electron 应用（Sprint2）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M356：v3 在 C/D live partial 6/10（C 3/5、D 3/5；10/10 恢复）；pred_log C 改善至 err −0.025~−0.029，但 D 仍 −0.091~−0.093；合成增广路线停；下一步 M357 等次日采集额度采真实多 extent 数据（4 extents×5 zooms，按 extent 留出） |
