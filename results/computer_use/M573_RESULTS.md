# M573 结果：Option A 数据规模 stage 2（seed62 新任务）**573-partial**——Scribus 19/20（task1 再次 `red_not_detected`）、Inkscape 20/20、Blender 20/20，共 **59/60 valid**、新增样本 **134**（seed60 129 + seed61 124 + seed62 134 = **387**）；冻结 M550 检测器 59/59 tol 内；无残留 / QGIS canonical ok；0 训练 / 3 次采集（31.4 分钟）

> 日期：2026-12-25（今日预算：训练 2 次/14.78 分钟 cap 600；采集 3→6、cap null）　预注册：`M573_PREREG.md`（573-collect-ok = 3 应用各 20/20 valid + JSON + 无残留 + QGIS ok；实际 Scribus 19/20 → **573-partial**）
> 成本：**0 训练**、3 次 live 采集（合计 1882.7s = 31.38 分钟）；数据仅新目录 `*_seed62`，seed60/seed61 与 GIMP 留出未动。

## 1. 采集结果（`experiments/computer_use/m573_{scribus,inkscape,blender}_seed62_collect.py`；输出 `results/computer_use/m573_*_seed62_collection.json` + `m573_seed62_collection_stats.json`）

| 应用 | valid / n | 新样本（pre+post） | 帧/唯一 | 秒 | 冻结 M550 边界忽略检测器（tol 0.004） | 错模板 FPR | 残留 / QGIS | 脚本 verdict |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Scribus v1 | **19/20**（task1 `red_not_detected`，同 seed61 现象） | 46 | 104/86 | 374.6 | **19/19 = 1.00**（max diff 0.00239） | 5.88%（20/340） | [] / ok | partial |
| Inkscape v7 | **20/20** | 48 | 108/88 | 515.6 | **20/20 = 1.00**（max 0.00292） | 3.72%（14/376） | [] / ok | collected-ok |
| Blender v1 | **20/20** | 40 | 100/76 | 992.5 | **20/20 = 1.00**（max 0.0） | 1.14%（4/350） | [] / ok | partial |
| **合计** | **59/60** | **134** | 312/250 | 1882.7（31.38 min） | **59/59 (100%)** | — | 无残留 / QGIS canonical | **573-partial** |

- 重复检查（`m573_check.py`）：Scribus 19 / Inkscape 20 组均为**有意 noop==post**；Blender 24 组 = 20 有意 noop==post + **4 组 pre==undo**（task5/10/12/16 可逆恒等；脚本 legacy 身份逻辑计为 accidental 致 partial；非数据损坏）。bad_png 0、frame_types_ok 全部 true。
- Blender 脚本 `generic_center` 仍为旧基线（最大饱和连通块），但本 seed 恰好 20/20、max diff 0.0；冻结 M550 边界忽略检测器复算同 20/20、max 0.0。
- 累计数据：seed60 129 + seed61 124 + seed62 134 = **387 训练样本**（valid 任务 60+59+59=178；按应用 Scribus 45+41+46=132、Inkscape 44+43+48=135、Blender 40+40+40=120 → 387）。
- 判定 **573-partial**（按预注册锁定：Scribus 19/20 未达各 20/20）：可用新数据 59 valid 任务 / 134 新样本；无残留、QGIS canonical ok。
- 中间自查脚本：`C:\Users\gf191\AppData\Local\Temp\opencode\m573_check.py`、`m573_stats.py`；汇总 `results/computer_use/m573_seed62_collection_stats.json`。

## 2. 边界

- 仅采集（0 训练）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；不宣称 H' 或任意界面已解。

## 3. 下一步（`M574`：Option A 趋势检验——合并 seed60+seed61+seed62 约 387 样本，同协议重训 key-dose 与像素位移两策略并在 GIMP 留出 20 任务离线评估；2 次训练预计 ~22 分钟、0 采集）

- 预注册草案：数据 = 3 训练应用三 seeds 全部 valid 任务 pre+post（Scribus 45+41+46=132 / Inkscape 44+43+48=135 / Blender 40+40+40=120 = **387**；GIMP 不参与训练，硬断言无 gimp）；同 13.7M `Phase1DualFrameNet`/seed0/Batch16/LR3e-4/400ep/MSE；策略 A key-dose（M555 口径）与策略 B 像素位移 d_c_norm×100（M568 口径，冻结 M550 检测器标签）；GIMP 留出 20 任务离线评估同 M571 指标（key exact/hit±1/MAE；像素视觉 px MAE/max、键当量 MAE、≤1 键率、clamp exact/hit±1/MAE；zero baseline），直接对比 M555（0.10/0.25/6.95）、M568（2.64px/12.55/0.05/0.20/0.25/7.50）、M571 253 样本（key 0.20/0.25/3.15；像素 1.03px/4.75/0.05/0.15/0.20/3.80）检验数据规模趋势是否延续；开训前 nightly_audit --fast PASS（crop_fit+label_health）+ 预注册 + 无并发；**判定 574-train-ok = 两训练 + GIMP 评估完成 + JSON/MD 保存**；0 采集；墙钟 ≤60 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M573：Option A seed62 采集 **573-partial**（Scribus 19/20 task1 red_not_detected、Inkscape 20/20、Blender 20/20；共 59/60 valid、新样本 134 → 合并 387；冻结 M550 检测器 59/59；无残留/QGIS canonical ok；1882.7s；0 训练/3 采集） |
