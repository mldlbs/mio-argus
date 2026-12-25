# M587 结果：路线 B 第二阶段准备（Scribus 颜色多样性采集脚本 + 色相无关检测器验证）**587-prep-ok**——306 既有 Scribus 帧等价 max diff **0.0**、5 色合成通过、seed63 20 任务色板 dry-run（每色 4）；0 训练/0 采集/不启动 Scribus

> 日期：2026-12-25（今日训练 7 次/85.36 分钟 cap 600；采集 7 cap null）　预注册：`M587_PREREG.md`（587-prep-ok = 等价验证 + 5 色合成 + 编译/dry-run + JSON/MD + check_status_numbers）
> 成本：**0 训练、0 采集**、不启动 Scribus；只读验证 1.17 秒（audit_env python）。

## 1. 准备与验证（`experiments/computer_use/m587_scribus_colordiverse_collect.py` + `m587_scribus_color_diverse_prep.py` → `results/computer_use/m587_scribus_color_diverse_prep.json`）

- 参数化采集脚本 `m587_scribus_colordiverse_collect.py`（基于 m545 复制；**未改既有脚本/数据**）：SEED=63、N_TASKS=20、OUT `m587_scribus_colordiverse_collection.json`、数据目录 `scribus_v1_colordiverse_seed63`、scratch `m587_colordiverse_sla`/`m587_colordiverse_gen_slas.py`；5 色板同 M583（红 #d33a3a/蓝 #3366cc/绿 #2e8b57/橙 #e07b00/紫 #8e44ad，每任务 `(task-1)%5`）；`gen_slas` 为每任务传 RGB 到 Scribus `defineColorRGB('ProbeColor', r,g,b)` + `setFillColor`（target_template 同色）；窗口目标检测由红专用 `detect_red` 替换为**色相无关** `detect_saturated`（HSV S>70 & V>70，连通域/面积/结构同 m403）；几何/位置/step 协议不变；编译通过（无 detect_red/ProbeRed/旧路径残留）。
- 只读验证结果：

| 验证 | 结果 |
|---|---|
| 既有 Scribus 帧（seed60/61/62）色相无关检测器 vs 冻结 M550 `generic_center` | **306 帧**，None 0/0，**max abs diff 0.0**，>1e-9 差异 0 → **通过** |
| 5 色合成色块（392×248 白底+灰干扰圆+已知矩形） | 5/5 通过 |
| seed63 20 任务色板 dry-run | 20 任务、5 色各 **4**、位置合法 → **通过** |
| 判定 | **587-prep-ok** |

- 中间产物：合成色块 `artifacts/computer_use/m5v/m587_swatches/`（gitignored）。

## 2. 边界

- 仅准备与只读验证（0 训练/0 采集/不启动 Scribus）；不宣称 H' 或任意界面已解。

## 3. 下一步（`M588`：Scribus 颜色多样性试点 live 采集——seed63 20 任务 × 5 色；0 训练；1 次 live 采集 ~6–7 分钟）

- 预注册草案：`experiments/computer_use/m587_scribus_colordiverse_collect.py` live 运行（1 次采集会话；20 任务 seed63、5 色各 4、新目录 `scribus_v1_colordiverse_seed63`，不改既有数据/GIMP 留出）；采前桌面会话探测 + 无残留进程 + QGIS canonical；记录 valid/20、每色任务数、帧数/重复（排除 intentional noop==post）、冻结 M550 检测器 tol 0.004 匹配率（整体/按色）、秒数、残留 pid、QGIS canonical；**判定 588-collect-ok = 20/20 valid + JSON 保存 + 无残留 + QGIS canonical ok（否则 partial 如实记录）**；0 训练；随后 M589 准备 Blender 颜色多样性（或合并训练检验三应用颜色多样性）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M587：Scribus 颜色多样性试点准备 **587-prep-ok**（306 帧检测器等价 max diff 0.0；5 色合成通过；20 任务色板 dry-run；0 训练/0 采集） |
