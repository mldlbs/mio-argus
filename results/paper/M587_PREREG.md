# M587 预注册（路线 B 第二阶段准备：Scribus 颜色多样性参数化采集脚本 + 色相无关检测器只读验证；0 训练/0 采集/不启动 Scribus）

> 日期：2026-12-25（今日训练 7 次/85.36 分钟，上限 600；采集 7、cap null；本步 **0 训练、0 采集**，只准备脚本 + 只读验证；墙钟 ≤20 分钟）
> 背景：M586 路线 B 结论：单应用/单 seed 颜色多样性不足，需三应用全量外观多样性；已准备 Inkscape（M583/584）；本步准备 Scribus 颜色多样性采集脚本（不改既有脚本/数据）：
> - 生成 `experiments/computer_use/m587_scribus_colordiverse_collect.py`（基于 m545 复制修改）：SEED=63、N_TASKS=20、OUT `m587_scribus_colordiverse_collection.json`、数据目录 `scribus_v1_colordiverse_seed63`、scratch `m587_colordiverse_sla`；5 色板同 M583（红 #d33a3a/蓝 #3366cc/绿 #2e8b57/橙 #e07b00/紫 #8e44ad，按 `(task-1)%5`）；Scribus SLA 生成器 `gen_slas` 为每任务设置对应 RGB 颜色（`defineColorRGB('ProbeColor', r,g,b)` + `setFillColor`；target_template 同色）；窗口目标检测由红专用 `detect_red` 替换为**色相无关** `detect_saturated`（同 m403 detect_red 连通域/面积结构，mask 为 HSV S>70 & V>70，与 M550 一致）；几何/位置/step 协议不变；不改既有脚本/数据/结果 JSON；
> - 只读验证脚本 `experiments/computer_use/m587_scribus_color_diverse_prep.py`：①在既有 Scribus seed60/61/62 全部 PNG 上用色相无关检测器复算中心，与冻结 M550 `generic_center` 逐帧比较 max abs diff ≤1e-9、None 数一致；②合成 5 色色块测试（同 M583，392×248 白底+灰干扰圆+已知矩形，每色误差 ≤0.002 归一化）；③ seed63 20 任务色板/位置 dry-run（期望每色 4 任务、位置合法）；输出 `results/computer_use/m587_scribus_color_diverse_prep.json` + `M587_RESULTS.md`；
> - 判定 **587-prep-ok = 等价验证通过 + 5 色合成通过 + 新脚本编译/dry-run 通过 + JSON/MD + check_status_numbers 通过**；0 训练/0 采集/不启动 Scribus；失败则如实记录不进入 live 采集。
> `moves:` H' 路线 B 第二阶段准备：Scribus 颜色多样性参数化采集脚本 + 色相无关检测器只读等价验证（0 采集）。
> `expected_delta:` m587 prep JSON + M587_RESULTS.md：既有 Scribus 帧数/等价 max diff/5 色合成/20 任务色板 dry-run；GOAL v3.05；changelog v3.32；判定 587-prep-ok；0 训练/0 采集。
> `stop_rule:` 只准备/只读验证：0 训练、0 采集、不启动 Scribus、不修改既有脚本/数据；合成图仅写 `artifacts/computer_use/m5v/m587_swatches/`；≤20 分钟；等价或合成失败如实记录并停止 live 计划。

## 1. 判定（锁定）
- **587-prep-ok**：等价验证 + 5 色合成 + 编译/dry-run + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：验证失败。

## 2. 边界
- 仅准备与只读验证（0 训练/0 采集/不启动应用）；不宣称 H' 或任意界面已解。
