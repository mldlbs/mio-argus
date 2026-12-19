# M350 结果：像素策略 v1 live 像素-only 闭环评测 **strong 10/10**（未见目标倍率、bridge 独立验证 10/10、恢复 10/10）

> 日期：2026-12-19　预注册：`M350_PREREG.md`（strong ≥8/10 成功且 10/10 恢复；partial 6–7；fail ≤5）
> 成本：**0 训练、0 采集**（live 评测，不保存截图数据）；live ~35s；今日训练预算 **6.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（QGIS pid 7508，canonical 基线 scale 318,059.20；策略只输入画布截图+目标 factor；bridge scale 仅评测器）

| Task | factor（未见） | steps | final rel_err | restored |
|---:|---:|---:|---:|---|
| 1 | 0.82 | 4 | 0.01585 | True |
| 2 | 0.82 | 2 | 0.01454 | True |
| 3 | 0.78 | 2 | 0.01298 | True |
| 4 | 0.92 | 1 | 0.02704 | True |
| 5 | 0.92 | 1 | 0.02704 | True |
| 6 | 0.78 | 2 | 0.01298 | True |
| 7 | 0.88 | 2 | 0.00827 | True |
| 8 | 0.97 | 1 | 0.02241 | True |
| 9 | 0.88 | 2 | 0.00827 | True |
| 10 | 0.97 | 1 | 0.02241 | True |

- **预注册判定 strong**：**10/10 成功**（全部 |scale−target|/target ≤0.03，范围 0.00827–0.02704）、**10/10 恢复 baseline**、按 factor 2/2 each；mean steps 1.8；0 错误/0 放弃。
- 策略：`policy_v1.pt`（127,984 参数，M349 训练；log 头预测 log_scale → dose 公式）；策略观测仅画布截图（196×124 resize）+ 数值目标 factor；**未使用 bridge/scale/UIA**；bridge `canvas.scale` 仅终局评测与 `set_extent` 复位。M347 的焦点修复（画布中心单击）确保 QGIS 前台。
- 0 训练/0 采集（未保存截图/轨迹数据）；QGIS pid 7508 保持运行并恢复 canonical 基线。

## 2. 边界

- 仅 QGIS 地图画布单任务族（缩放）、单 basline extent（canonical 中国 extent）、5 个未见 factor、10 tasks；策略只在 M347 单 extent 数据上训练（127,984 参数、42 真步×6 增广）；未与其他基线/8B 对比；非通用 GUI/非成本主张；未保存评测数据。

## 3. 下一步（`M351`：像素策略 v1 跨 extent live 泛化评测）

- 写 M351 预注册（0 训练/0 采集）：在 QGIS pid 7508 上改用**不同起始视图 extent**（如 2 个新 base extent：更广/更偏区域，由 bridge `set_extent` 设置并读初始 scale）作为 task 起点；目标为相对 canonical 基线的绝对 target factor（未见 [0.78,0.82,0.88,0.92,0.97] 或新 factor）±3%；每 extent 5 factors×1=10 tasks（2 extents×5=10）；策略输入仍仅画布截图+目标 factor；评测器 bridge scale 验证并恢复 canonical/extent；判据 strong ≥8/10、partial 6–7、fail ≤5；检验视觉策略是否只记住 canonical 地图画面而不泛化到不同地图视野。
- 之后：M352+ 把同一数据→训练→live 评测范式移植到非地图应用（Scribus/Inkscape/Obsidian Canvas 等）验证主场景多类别泛化。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M350：像素策略 v1 live 像素-only 闭环 strong 10/10（未见 factor 0.78–0.97；final err 0.00827–0.02704；10/10 恢复；mean 1.8 步）；0 训练/0 采集；下一步 M351 跨 extent 泛化评测 |
