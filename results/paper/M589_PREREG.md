# M589 预注册（路线 B 第三应用准备：Blender 颜色多样性参数化采集脚本 + 色相无关检测器只读验证；0 训练/0 采集/不启动 Blender）

> 日期：2026-12-25（今日训练 7 次/85.36 分钟，上限 600；采集 8、cap null；本步 **0 训练、0 采集**，只准备脚本 + 只读验证；墙钟 ≤20 分钟）
> 背景：M586 路线 B 需三应用全量外观多样性；Inkscape（49 样本）与 Scribus（44 样本）颜色多样性已采集；本步准备第三应用 Blender：
> - 生成 `experiments/computer_use/m589_blender_colordiverse_collect.py`（基于 m549 复制修改）：SEED=63、N_TASKS=20、OUT `m589_blender_colordiverse_collection.json`、数据目录 `blender_v1_colordiverse_seed63`、scratch `m589_colordiverse_blends`；5 色板同 M583/587（按 `(task-1)%5`）；`generate_all_blends` 参数化为每任务材质颜色（hex→linear RGB 写入 `diffuse_color` 与 Principled BSDF Base/Emission Color，Emission Strength 1.0；target_template 任务同色）；`wait_magenta`/`move_delta_retry` 内品红检测替换为**色相无关** `detect_saturated/wait_saturated`（HSV S>70 & V>70，面积≥3000；与 M550 一致）；几何/位置/step 协议不变；不改既有脚本/数据；
> - 只读验证 `experiments/computer_use/m589_blender_color_diverse_prep.py`：①在既有 Blender seed60/61/62 全部 PNG 上色相无关检测器 vs 冻结 M550 `generic_center` 逐帧比较 max abs diff ≤1e-9、None 一致；②5 色合成色块测试通过；③ seed63 20 任务色板/位置/线性 RGB dry-run（每色 4、linear RGB 合法）；输出 `results/computer_use/m589_blender_color_diverse_prep.json` + `M589_RESULTS.md`；
> - 判定 **589-prep-ok = 等价验证 + 合成 + 编译/dry-run + JSON/MD + check_status_numbers 通过**；0 训练/0 采集/不启动 Blender；失败如实记录不进入 live 采集。
> `moves:` H' 路线 B 第三应用准备：Blender 颜色多样性参数化采集脚本 + 色相无关检测器只读验证（0 采集）。
> `expected_delta:` m589 prep JSON + M589_RESULTS.md：既有 Blender 帧数/等价 max diff/5 色合成/20 任务色板与 linear RGB dry-run；GOAL v3.07；changelog v3.34；判定 589-prep-ok；0 训练/0 采集。
> `stop_rule:` 只准备/只读验证：0 训练、0 采集、不启动 Blender、不修改既有脚本/数据；合成图仅写 `artifacts/computer_use/m5v/m589_swatches/`；≤20 分钟；等价/合成/参数化失败如实记录并停止 live 计划。

## 1. 判定（锁定）
- **589-prep-ok**：等价验证 + 5 色合成 + 编译/dry-run + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：验证失败。

## 2. 边界
- 仅准备与只读验证（0 训练/0 采集/不启动应用）；不宣称 H' 或任意界面已解。
