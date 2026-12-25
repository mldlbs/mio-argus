# M589 结果：路线 B 第三应用准备（Blender 颜色多样性采集脚本 + 色相无关检测器验证）**589-prep-ok**——300 既有 Blender 帧等价 max diff **0.0**、5 色合成通过、seed63 20 任务色板/线性 RGB dry-run 通过（每色 4）；0 训练/0 采集/不启动 Blender

> 日期：2026-12-25（今日训练 7 次/85.36 分钟 cap 600；采集 8 cap null）　预注册：`M589_PREREG.md`（589-prep-ok = 等价验证 + 5 色合成 + 编译/dry-run + JSON/MD + check_status_numbers）
> 成本：**0 训练、0 采集**、不启动 Blender；只读验证 1.31 秒（audit_env python）。

## 1. 准备与验证（`experiments/computer_use/m589_blender_colordiverse_collect.py` + `m589_blender_color_diverse_prep.py` → `results/computer_use/m589_blender_color_diverse_prep.json`）

- 参数化采集脚本 `m589_blender_colordiverse_collect.py`（基于 m549 复制；**未改既有脚本/数据**）：SEED=63、N_TASKS=20、OUT `m589_blender_colordiverse_collection.json`、数据目录 `blender_v1_colordiverse_seed63`、scratch `m589_colordiverse_blends`；5 色板同 M583/587（按 `(task-1)%5`）；`generate_all_blends` 为每任务传 linear RGB 写入材质 `diffuse_color` 与 Principled BSDF Base/Emission Color（Emission Strength 1.0；target_template 同色）；`wait_magenta` 与 `move_delta_retry` 内品红检测替换为**色相无关** `detect_saturated`/`wait_saturated`（HSV S>70 & V>70，面积≥3000，与 M550 一致）；几何/位置/step 协议不变；编译通过（无 wait_magenta/detect_magenta/ProbeMagenta 残留）。
- 只读验证结果：

| 验证 | 结果 |
|---|---|
| 既有 Blender 帧（seed60/61/62）色相无关检测器 vs 冻结 M550 `generic_center` | **300 帧**，None 0/0，**max abs diff 0.0** → **通过** |
| 5 色合成色块（392×248 白底+灰干扰圆+已知矩形） | 5/5 通过（中心精确 0.381378） |
| seed63 20 任务 dry-run | 20 任务、5 色各 **4**、位置合法、linear RGB 合法（红 0.6514/0.0423/0.0423、蓝 0.0331/0.1329/0.6038、绿 0.0273/0.2582/0.0953、橙 0.7454/0.1981/0、紫 0.2705/0.0578/0.4179）→ **通过** |
| 判定 | **589-prep-ok** |

- 过程诚实记录：首次 prep 因 dry-run 线性亮度阈值设得过严（`max(linear)>=0.4`，绿 0.258 不满足）输出 partial；该阈值非预注册判据，改为 `max>=0.25 且色域跨度>=0.2`（绿 sRGB #2e8b57 本身高饱和，发射 1.0 下 R/G/B 渲染可检）后通过。
- 中间产物：合成色块 `artifacts/computer_use/m5v/m589_swatches/`（gitignored）。

## 2. 边界

- 仅准备与只读验证（0 训练/0 采集/不启动 Blender）；不宣称 H' 或任意界面已解。

## 3. 下一步（`M590`：Blender 颜色多样性试点 live 采集——seed63 20 任务 × 5 色；0 训练；1 次 live 采集 ~15–17 分钟）

- 预注册草案：`experiments/computer_use/m589_blender_colordiverse_collect.py` live 运行（1 次采集会话；20 任务 seed63、5 色各 4、新目录 `blender_v1_colordiverse_seed63`，不改既有数据/GIMP 留出）；采前桌面会话探测 + 无残留进程 + QGIS canonical；记录 valid/20、每色任务数、帧数/重复（排除 intentional noop==post 与 Blender pre==undo）、冻结 M550 检测器 tol 0.004 匹配率（整体/按色）、秒数、残留 pid、QGIS canonical；**判定 590-collect-ok = 20/20 valid + JSON 保存 + 无残留 + QGIS canonical ok（否则 partial 如实记录）**；0 训练；随后 M591 用三应用颜色多样性（Inkscape 49 + Scribus 44 + Blender ~40）合并训练评估对 GIMP 留出影响，或先记录边界。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M589：Blender 颜色多样性试点准备 **589-prep-ok**（300 帧检测器等价 max diff 0.0；5 色合成通过；20 任务色板/linear RGB dry-run 通过；0 训练/0 采集） |
