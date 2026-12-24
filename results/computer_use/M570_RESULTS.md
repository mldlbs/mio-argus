# M570 结果：Option A 跨应用数据扩规模（seed61 新任务）**570-partial**——Scribus 19/20（task1 red_not_detected）、Inkscape 20/20、Blender 20/20，共 **59/60 valid**、新增训练样本 **124**（seed60 129 → 合并约 253）；无残留/QGIS canonical ok；0 训练/3 次采集（~29.6 分钟）

> 日期：2026-12-25（预算日 2026-12-25：训练 0/600 分钟；采集 3、cap null）　预注册：`M570_PREREG.md`（570-collect-ok = 3 应用各 20/20 valid + JSON + 无残留 + QGIS ok；实际 Scribus 19/20 → **570-partial**）
> 成本：**0 训练**、3 次 live 采集（合计 1774.6s = 29.58 分钟）；数据仅新目录 `*_seed61`，seed60/GIMP 留出未动。

## 1. 采集结果（`experiments/computer_use/m570_{scribus,inkscape,blender}_seed61_collect.py`；输出 `results/computer_use/m570_*_seed61_collection.json` + `m570_seed61_collection_stats.json`）

| 应用 | valid / n | 新训练样本（pre+post） | 帧/唯一 | 秒 | 冻结 M550 边界忽略检测器（tol 0.004） | 错模板 FPR | 残留 / QGIS | 脚本 verdict |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Scribus v1 | **19/20**（task1 `red_not_detected`） | 41 | 99/80 | 354.7 | **19/19 = 1.00**（max diff 0.00128） | 7.65%（26/340） | [] / ok | partial |
| Inkscape v7 | **20/20** | 43 | 103/83 | 479.6 | 17/20 = 0.85（max 0.00511；3 任务 0.0045–0.0051 略超） | 2.89%（11/380） | [] / ok | collected-ok |
| Blender v1 | **20/20** | 40 | 100/75 | 940.3 | **20/20 = 1.00**（max 0.0） | 1.10%（4/362） | [] / ok | partial |
| **合计** | **59/60** | **124** | 302/238 | 1774.6（29.58 min） | 56/59（94.9%） | — | 无残留 / QGIS canonical | **570-partial** |

- 重复检查（独立脚本 `m570_check`）：Scribus 19/Inkscape 20 组重复均为**有意 noop==post**；Blender 25 组 = 20 有意 noop==post + **5 组 pre==undo**（可逆控制：undo 后回到起始态；脚本 legacy 身份逻辑把这些计为 accidental 导致脚本 partial；非数据损坏）。bad_png 0、frame_types_ok 全部 true。
- 注：Blender 脚本内 `generic_center` 仍是旧基线（最大饱和连通块、不忽略贴边），其摘要 19/20/max diff 0.585 是旧检测器被 UI 元素干扰的已知现象；冻结 M550 边界忽略检测器复算为 **20/20、max diff 0.0**。
- Inkscape 3 任务最终中心差 0.0045–0.0051 略超 0.004（非采集失败：6 个任务 final_x 距 target ±2 px，与 seed60 同类 3/20 的 ±2 px 相同，源于 step=2 px/键与动作上限的量化；仅记录阈值边界，不调阈值）。
- 判定 **570-partial**（按预注册锁定：Scribus 19/20 未达各 20/20）：可用新数据 59 valid 任务 / 124 新样本，合并 seed60（129）≈ **253 样本**；无残留、QGIS canonical ok。
- 中间自查/脚本（保留）：`C:\Users\gf191\AppData\Local\Temp\opencode\m570_check.py`、`m570_stats.py`；结果汇总 `results/computer_use/m570_seed61_collection_stats.json`。

## 2. 边界

- 仅采集（0 训练）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；不宣称 H' 或任意界面已解。

## 3. 下一步（`M571`：选项 A 数据规模检验——合并 seed60+seed61 约 253 样本，同协议重训 key-dose（M555 协议）与像素位移（M568 协议）两个 13.7M 策略并在 GIMP 留出 20 任务离线评估；2 次训练 ~8 分钟；0 采集）

- 预注册草案：加载 seed60+seed61 的 3 训练应用（Scribus/Inkscape/Blender）valid 任务生成样本（seed61 Scribus 19 任务，共 ~253 样本；GIMP 留出仍不参与训练，硬断言无 gimp）；同 `Phase1DualFrameNet` 13.7M、seed0/Batch16/LR3e-4/400 epochs；① key-dose 目标（M555 口径，dose clamp ±15）② d_c_norm 目标（M568 口径，冻结 M550 检测器标签）；各训 1 次保存 checkpoint；GIMP 留出 20 任务离线评估同 M555/M568 口径（key-dose exact/hit1/MAE；pixel-shift 视觉 px MAE/键当量 MAE/≤1 键/ clamp exact/hit1/MAE）；对比 seed60-only 基线（M555 0.10/0.25/6.95；M568 0.20/0.25/7.50/视觉2.64px）与 M565 手工 18/20；开训前 nightly_audit --fast PASS（crop_fit+label_health）+ 本预注册 + 无并发训练；**判定 571-train-ok = 两次训练 + GIMP 留出评估完成并保存 JSON/MD**；0 采集；总墙钟 ≤30 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M570：Option A seed61 采集 **570-partial**（Scribus 19/20/Inkscape 20/20/Blender 20/20，共 59/60 valid、124 新样本、合并 ~253；冻结 M550 检测器 56/59 tol 内、Blender 20/20、Scribus 19/19、Inkscape 17/20；无残留/QGIS canonical ok；1774.6s；0 训练/3 采集） |
