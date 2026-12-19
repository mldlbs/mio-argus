# M347 结果（M346 重试）：Sprint1 QGIS 像素缩放 30-task 批 **strong 30/30**（oracle 30/30 达成、30/30 恢复；54 步/54 张有效截图）

> 日期：2026-12-19　预注册：`M347_PREREG.md`（strong=30/30 & restored 30/30；partial 24–29；fail <24/预检失败）
> 成本：**0 训练、1 次采集（2/2 上限）**；live ~1 分钟；今日训练预算 **4.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（QGIS pid 7508；canonical 基线 extent [115.123,39.401,117.802,41.100] → scale 318,059.20）

| 项 | 值 |
|---|---|
| 模态防护 / 前景 | `close_dialogs` closed 0；初始前景是 `WorkBuddy AI`(pid 9992)，不是 QGIS |
| 预检 | 点击画布中心 (1278,743) 后前景变为 `Untitled Project — QGIS`(7508)；`scroll(+3)` → factor **0.97561** → 预检通过 |
| 任务批 | 30 tasks（factor 0.75/0.80/0.85/0.90/0.95 各 6；oracle dose cap 15/step ≤6 步） |
| 达成 | **30/30 成功**；final rel err 0.0025–0.0039（±3% 内）；mean steps 1.8（0.75→3 步、0.80→2 步、0.85→2 步、0.90→1 步、0.95→1 步） |
| 步数 / 数据 | **54 步**、**54 张画布截图**（1956×1241，策略观测数据）+ 动作/scale 轨迹；存 `artifacts/computer_use/m5v/sprint1/` + manifest |
| 基线恢复 | **30/30 restored=True**（`set_extent` 精确恢复） |
| 清理 | QGIS pid 7508 保留运行；无其他残留 |
| **预注册判定** | **strong**（`strong_30_of_30=true`） |

- 关键修正：M346 失败是前景并非 QGIS（及 Save Project 模态）；M347 在预检前先点击画布中心将焦点切到 QGIS 主窗并验证 scroll factor，再跑批，全部成功。模态防护/close_dialogs 保留但本轮未触发关闭。
- 数据用途：54 条（画布截图 → 滚轮动作/scale 前/后/目标）用于训练小像素策略（M348 训练，0 采集）。
- 0 训练；采集计第 2 次（2/2 满）；未点 UI 控件（仅画布左键聚焦单击，Pan Map 无拖拽）；未输入/未写文件（仅 artifacts/results）；QGIS 保持运行。

## 2. 边界

- 仅 oracle（用 bridge scale 反馈计算 dose）成功验证任务机制与数据；策略尚未训练/评测；仅 QGIS 地图画布单任务族（缩放），非能力/成本主张；数据仅 54 样本、同一 extent；0 训练。

## 3. 下一步（`M348`：用 54 条已存像素样本训练小像素策略 v0，离线评测；0 采集）

- 写 M348 预注册：读取 `artifacts/computer_use/m5v/sprint1/manifest.json` 的 54 条样本（PNG 1956×1241 → 预处理缩小/裁剪至策略输入如 196×124 灰度/RGB；输入=截图 + target scale/factor 数值；输出=预测所需滚轮 dose 或 log-scale）；按 task 划分 train 24 tasks / held-out 6 tasks；训练小型 CNN/MLP（参数量 ≤10^8，GPU/CPU，记录秒数与参数量；训练预算计 ≤1.0 分钟）；输出离线指标（dose MAE / 命中±2 / 闭式模拟成功率），保存 checkpoint+JSON；0 采集；若离线评测<80% 或过拟合（训练/held-out 差距大）记录 actual 并下一步决定扩数据或改模型；不得宣称 live 成功率。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M347：M346 重试 strong 30/30（预检 scroll factor 0.97561；30/30 达成、30/30 恢复；54 步/54 截图有效数据；mean steps 1.8）；采集 2/2；0 训练；下一步 M348 小像素策略离线训练/评测 |
