# M583 结果：外观多样性试点准备（Inkscape 颜色多样性采集脚本 + 色相无关检测器验证）**583-prep-ok**——315 既有 Inkscape 帧等价 max diff **0.0**、5 色合成色块全通过、seed63 20 任务色板 dry-run 通过（每色 4 任务）；0 训练/0 采集/不启动 Inkscape

> 日期：2026-12-25（今日训练 6 次/72.62 分钟 cap 600；采集 6 cap null）　预注册：`M583_PREREG.md`（583-prep-ok = 等价验证 + 5 色合成 + 编译/dry-run + JSON/MD + check_status_numbers）
> 成本：**0 训练、0 采集**、不启动 Inkscape；只读验证 1.29 秒（audit_env python）。

## 1. 准备与验证（`experiments/computer_use/m583_inkscape_colordiverse_collect.py` + `m583_inkscape_color_diverse_prep.py` → `results/computer_use/m583_inkscape_color_diverse_prep.json`）

- 参数化采集脚本 `m583_inkscape_colordiverse_collect.py`（基于 m547 复制；**未改既有脚本/数据**）：SEED=63、N_TASKS=20、OUT `m583_inkscape_colordiverse_collection.json`、数据目录 `inkscape_v7_colordiverse_seed63`、scratch `m583_colordiverse_svg`；色板 `PALETTE = ["#d33a3a","#3366cc","#2e8b57","#e07b00","#8e44ad"]`（红/蓝/绿/橙/紫，每任务按 `(task-1)%5` 分配，rect 与 target_template 同色）；干扰圆改中性灰 `#808080`；窗口目标检测由红色专用 `central_red_component` 替换为**色相无关** `central_saturated_component`（HSV S>70 & V>70，连通域/面积/裁剪与 m374 一致）；几何/位置/step 协议不变；编译通过。
- 只读验证结果：

| 验证 | 结果 |
|---|---|
| 既有 Inkscape 帧（seed60/61/62）色相无关检测器 vs 冻结 M550 `generic_center` | **315 帧**，None 0/0，**max abs diff 0.0**，>1e-9 差异 0 → **通过** |
| 5 色合成色块（392×248 白底 + 灰干扰圆 + 已知矩形） | 5/5 通过（中心误差 ≤0.002 归一化宽度） |
| seed63 20 任务色板 dry-run | 20 任务、5 色各 **4** 任务、位置范围合法 → **通过** |
| 判定 | **583-prep-ok** |

- 中间产物：合成色块 `artifacts/computer_use/m5v/m583_swatches/`（gitignored）。

## 2. 边界

- 仅准备与只读验证（0 训练/0 采集/不启动 Inkscape）；不宣称 H' 或任意界面已解。

## 3. 下一步（`M584`：Inkscape 颜色多样性试点 live 采集——seed63 20 任务 × 5 色；0 训练；1 次 live 采集 ~9–10 分钟）

- 预注册草案：`experiments/computer_use/m583_inkscape_colordiverse_collect.py` live 运行（1 次采集会话；20 任务 seed63、5 色各 4 任务、新目录 `inkscape_v7_colordiverse_seed63`，不改既有数据/GIMP 留出）；采前桌面会话探测 + 无残留进程 + QGIS canonical；记录 valid/20、按颜色任务数、帧数/重复（排除 intentional noop==post）、冻结 M550 检测器 tol 内率（按颜色分组）、秒数、残留 pid、QGIS canonical；**判定 584-collect-ok = 20/20 valid + JSON 保存 + 无残留 + QGIS canonical ok（否则 partial 如实记录）**；0 训练；随后 M585 用该颜色多样性数据与既有 387 样本合并（~407 样本）或仅替换 Inkscape 部分训练检验颜色多样性对 GIMP 留出的影响，或先扩至 Scribus/Blender 颜色多样性（需后续预注册）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M583：Inkscape 颜色多样性试点准备 **583-prep-ok**（315 帧检测器等价 max diff 0.0；5 色合成通过；20 任务色板 dry-run；0 训练/0 采集） |
