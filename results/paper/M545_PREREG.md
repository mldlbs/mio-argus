# M545 预注册（H' Phase-1：Scribus Task A 视觉目标采集——20 任务 seed60，5 类帧 pre/target_template/post/noop/undo；1 次采集会话；0 训练）

> 日期：2026-12-24（今日训练 0/600 分钟；采集 0→1，cap null；本步 **0 训练**、1 次采集会话；墙钟 ≤30 分钟）
> 背景：M543 定义 Task A（当前截图 + 目标模板截图 → 统一 left/right 按键；通用像素成功判定）；M544 完成 4 应用 20 任务 dry-run 与帧 schema。本步从 m404 Scribus 协议适配 `experiments/computer_use/m545_phase1_scribus_collect.py`，采集 Scribus v1 20 任务 seed60（与 m544 dry-run 同一生成器，start 24–216/target 12–236，排除既有对），每任务：
> ① `pre.png`（动作前状态）；② `target_template.png`（用 Scribus 无头生成 target_x 位置 SLA 后 GUI 打开截屏——仅采集初始化，不向策略提供数字 x）；③ 每步 `stepXX_post.png`（动作后截图）；④ `noop_01.png`（最终状态等待 0.8s 无动作重截屏，配合最终 post 帧校准未变化差分基线）；⑤ `undo.png`（反向 1 键后截图，校验可逆性像素差）；记录 manifest（含 x 仅审计）与通用像素统计（对象检测/位置/成功匹配/wrong-template 假阳性/no-op 差分/undo 差分）。
> 产物：`artifacts/computer_use/m5v/phase1_screenshot_target_v1/scribus_v1/`（PNG+manifest，gitignored） + `results/computer_use/m545_phase1_scribus_collection.json` + `M545_RESULTS.md`。
> `moves:` H' Phase-1：采集 Scribus Task A 视觉目标/前后/no-op/undo 帧（1 采集会话，0 训练）。
> `expected_delta:` 20 任务 5 类帧齐全唯一 + manifest + 通用像素校准统计；**判定 545-collect-ok = 20/20 有效任务（reset/selection/success）+ 5 类帧齐全且 PNG 有效唯一 + 无残留 pid + QGIS canonical ok**；0 训练；1 采集会话。
> `stop_rule:` ≤30 分钟单次采集；0 训练；仅终止自有 Scribus 进程；数据/临时文件仅 `artifacts/computer_use/m5v/`；保持/核验 QGIS canonical；不重训 Florence；中断保存已完成部分与部分 JSON。

## 1. 判定（锁定）
- **545-collect-ok**：20/20 有效 + 5 类帧齐全唯一 + manifest/统计写入 + 无残留 + QGIS canonical ok；
- **partial**：有效 ≥15/20 或小问题；**fail**：<15 或采集失败。

## 2. 边界
- 1 次 Scribus 采集会话（0 训练）；采集对象仅 Scribus（训练应用之一；GIMP 留出未接触）；目标模板仅用作视觉输入；通用像素统计为 Phase-1 反馈校准数据，不宣称任意界面已解。
