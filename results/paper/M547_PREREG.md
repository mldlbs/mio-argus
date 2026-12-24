# M547 预注册（H' Phase-1：Inkscape v7 Task A 视觉目标采集——20 任务 seed60，5 类帧；1 采集会话；0 训练）

> 日期：2026-12-24（今日训练 0/600 分钟；采集 1→2，cap null；本步 **0 训练**、1 次采集会话；墙钟 ≤30 分钟）
> 背景：M546 接受 M545 Scribus 数据并校准 `tol=0.002`；本步按 M543 Task A 协议采集 Inkscape v7（训练应用；GIMP 留出零接触）：20 任务 seed60（与 m544 dry-run 同生成器：start 16–196、target 10–210、step 2/key，排除既有对）；每任务采集 `pre.png`、`target_template.png`（target_x 位置 SVG 以同 fullscreen/'5' 校准 viewport 截屏）、`stepXX_post.png`、`noop_01.png`（同状态对照）、`undo.png`（反向 1 键）；协议参考 m395/m458：ensure_fullscreen 可见≥2500×1350、focus、blank click+'5'、red area 校准 [200000,350000]、selection verify Right1(+2.0)/Left1 回、SVG parse_rect 校验；manifest 含 x 仅审计；只在截图/通用像素统计上做校准（tol=0.002 success/wrong-template FPR/noop diff/undo diff）；GIMP 不接触。
> `moves:` H' Phase-1：采集 Inkscape Task A 视觉目标/前后/no-op/undo 帧（1 采集会话，0 训练）。
> `expected_delta:` 20 任务 5 类帧 + manifest + 通用像素校准（tol=0.002）；**判定 547-collect-ok = 20/20 有效（reset/selection/success/template）+ 5 类帧齐全（允许 noop==final post 有意相同）+ 无坏图 + 无残留 pid + QGIS canonical ok**；0 训练；1 采集会话。
> `stop_rule:` ≤30 分钟单次采集；0 训练；仅终止自有 Inkscape 进程；数据/临时文件仅 `artifacts/computer_use/m5v/`；保持/核验 QGIS canonical；不重训 Florence；中断保存已完成部分与部分 JSON。

## 1. 判定（锁定）
- **547-collect-ok**：20/20 有效 + 5 类帧齐全 + manifest/校准写入 + 无残留 + QGIS canonical ok；
- **partial**：有效 ≥15/20 或小问题；**fail**：<15 或采集失败。

## 2. 边界
- 1 次 Inkscape 采集会话（0 训练）；目标模板只作视觉输入；tol=0.002 在 Inkscape 训练数据上复核（不得用 GIMP 调参）；单模板 Task A。
