# M588 结果：路线 B 第二阶段 live 采集（Scribus seed63 5 色 × 20 任务）**588-partial**——19/20 valid（task1 再次 `red_not_detected`）、红 3 任务其余 4 色各 4、新增样本 **44**（pre+post）；M550 检测器 tol 0.004 **19/19**、max diff 0.00131；无残留/QGIS canonical ok；1 采集 354.3s、0 训练

> 日期：2026-12-25（今日预算：训练 7 次/85.36 分钟 cap 600；采集 7→8、cap null）　预注册：`M588_PREREG.md`（588-collect-ok = 20/20 valid + JSON + 无残留 + QGIS canonical ok；实际 Scribus 19/20 → **588-partial**）
> 成本：**1 次 live 采集（354.3s = 5.91 分钟）**、0 训练；新数据仅在 `scribus_v1_colordiverse_seed63`；既有 seed60/61/62 与 GIMP 留出未动。首次启动因复制脚本 spec 解包 bug 未启动 Scribus 即失败，修复 `for *_, p in specs` 后重跑完成。

## 1. 采集结果（`experiments/computer_use/m587_scribus_colordiverse_collect.py` → `results/computer_use/m587_scribus_colordiverse_collection.json`）

| 指标 | 结果 |
|---|---|
| valid / n | **19 / 20**（task1 `red_not_detected`，与 Scribus seed61/62 相同 task1 现象；0 其他错误） |
| 每色 valid 任务 | 红 #d33a3a 3（task1 失败）、蓝 #3366cc 4、绿 #2e8b57 4、橙 #e07b00 4、紫 #8e44ad 4 |
| 帧数 / 唯一 | 102 / 83；19 组重复均为有意 noop==post，意外重复 0、bad_png 0 |
| 新训练样本（pre+post） | **44**（19 pre + 25 step post；按色红 7/蓝 10/绿 10/橙 9/紫 8） |
| 冻结 M550 检测器（tol 0.004，final vs target template） | **19/19 = 1.00**（max diff 0.00131）；按色红 3/3、其余 4/4 |
| 环境 | remaining_pids []、QGIS canonical ok；耗时 354.3s（5.91 分钟） |

- 判定 **588-partial**（预注册锁定：Scribus 19/20）；5 色实测中所有有效任务均被通用检测器稳定定位（中心差 ≤0.00131）。
- 累计数据：基础 387 样本（seed60/61/62 三应用）+ Inkscape 颜色多样性 seed63 49 + Scribus 颜色多样性 seed63 44 = **480 样本**（三应用颜色多样性尚缺 Blender）。

## 2. 边界

- 仅采集（0 训练）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象（颜色扩展试点）；不宣称 H' 或任意界面已解。

## 3. 下一步（`M589`：路线 B 第三应用准备——Blender 颜色多样性参数化采集脚本 + 色相无关检测器只读验证；0 训练/0 采集/不启动 Blender）

- 预注册草案：仿 M583/M587 模式，基于 m549/m570_blender 脚本生成 `experiments/computer_use/m589_blender_colordiverse_collect.py`（SEED=63、N_TASKS=20、新输出 `m589_blender_colordiverse_collection.json`、数据目录 `blender_v1_colordiverse_seed63`、scratch `m589_colordiverse_blends`；5 色板同 M583/587；需检查 m411_blender_v1_collection.py `generate_all_blends` 的对象/材质颜色（当前 magenta）如何参数化为任务色；窗口检测 `wait_magenta` 替换为色相无关饱和检测 `wait_saturated`/HSV S>70&V>70；几何/位置/step 协议不变）；只读验证脚本 `m589_blender_color_diverse_prep.py`：①既有 Blender seed60/61/62 全部 PNG 上色相无关检测器 vs 冻结 M550 `generic_center` 要求 max abs diff ≤1e-9、None 一致；②5 色合成色块通过；③ seed63 20 任务色板/位置 dry-run（每色 4）；输出 `results/computer_use/m589_blender_color_diverse_prep.json` + `M589_RESULTS.md`；判定 **589-prep-ok = 等价 + 合成 + 编译/dry-run + JSON/MD + check_status_numbers**；0 训练/0 采集/不启动 Blender。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M588：Scribus 颜色多样性试点 live 采集 **588-partial**（19/20 valid、task1 red_not_detected、4 色 4/红 3、新样本 44→累计 480、102 PNG/83 唯一、M550 检测器 19/19 max 0.00131、无残留/QGIS ok；1 采集 354.3s/0 训练） |
