# M583 预注册（外观多样性试点准备：Inkscape SVG 颜色多样性参数化采集脚本 + 色相无关检测器只读验证；0 训练/0 采集/不启动 Inkscape）

> 日期：2026-12-25（今日训练 6 次/72.62 分钟，上限 600；采集 6、cap null；本步 **0 训练、0 采集**，只准备脚本 + 只读验证；墙钟 ≤20 分钟）
> 背景：M582 扫描表明路线 A（预训练骨干）离线阻塞；路线 B（外观多样性）唯一离线可行，红/品红硬编码在 Scribus/Inkscape/Blender 脚本中。本步先做 Inkscape 试点准备（不改既有脚本/数据）：
> - 生成参数化采集脚本 `experiments/computer_use/m583_inkscape_colordiverse_collect.py`（基于 m547/m570 Inkscape 采集脚本复制修改，新输出 `results/computer_use/m583_inkscape_colordiverse_collection.json`、数据目录 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/inkscape_v7_colordiverse_seed63`、scratch `m583_colordiverse_svg`；SEED=63、N_TASKS=20）：每任务颜色从固定饱和调色板按 `PALETTE[(task-1)%5]` 分配：`#d33a3a`（红）、`#3366cc`（蓝）、`#2e8b57`（绿）、`#e07b00`（橙）、`#8e44ad`（紫）；SVG rect fill=任务色（target_template 同色），干扰圆改为中性灰 `#808080`（低饱和不干扰）；采集内窗口目标检测由 `central_red_component`（红专用）替换为**色相无关** `central_saturated_component`（同 m374 裁剪/连通域/面积逻辑，mask 为 HSV S>70 & V>70，与 M550 通用检测器一致）；几何/位置/step 协议不变（400×300 SVG，rect 180×120，position gen_tasks seed63）；
> - 只读验证脚本 `experiments/computer_use/m583_inkscape_color_diverse_prep.py`：①在既有 Inkscape seed60/seed61/seed62 全部 PNG（pre/target_template/step post/noop/undo）上用色相无关检测器复算中心，与冻结 M550 `generic_center`（m551 实现）逐帧比较，要求 max abs diff ≤1e-9、None 数一致；②合成 5 色色块测试（392×248 白底+灰干扰圆+已知位置矩形，每色检测中心与几何中心误差 ≤0.002 归一化宽度）；③`--dry-run` 输出 seed63 20 任务调色板分配/位置合法性（不启动 Inkscape）；输出 `results/computer_use/m583_inkscape_color_diverse_prep.json` + `M583_RESULTS.md`；
> - 判定 **583-prep-ok = 检测器等价验证通过 + 5 色合成测试通过 + 新采集脚本编译/dry-run 通过 + JSON/MD + check_status_numbers 通过**；0 训练/0 采集；不启动 Inkscape；不修改既有脚本/数据/结果 JSON；失败则如实记录不进入 live 采集。
> `moves:` H' 路线 B 准备：Inkscape 颜色多样性参数化采集脚本 + 色相无关检测器只读等价验证（0 采集）。
> `expected_delta:` m583 prep JSON + M583_RESULTS.md：既有帧数/等价 max diff/合成 5 色测试/20 任务色板 dry-run；GOAL v3.01；changelog v3.28；判定 583-prep-ok；0 训练/0 采集。
> `stop_rule:` 只准备/只读验证：0 训练、0 采集、不启动 Inkscape、不修改既有脚本/数据；合成图仅写 `artifacts/computer_use/m5v/m583_swatches/`；≤20 分钟；检测器等价或合成测试失败则如实记录并停止 live 计划。

## 1. 判定（锁定）
- **583-prep-ok**：等价验证 + 5 色合成测试 + 编译/dry-run + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：验证失败。

## 2. 边界
- 仅准备与只读验证（0 训练/0 采集/不启动应用）；不宣称 H' 或任意界面已解。
