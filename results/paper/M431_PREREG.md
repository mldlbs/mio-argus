# M431 预注册（M5-V 最终只读证据核验/摘要；blocking-instrument；0 训练/0 采集）

> 日期：2026-12-21（今日训练 3.1/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**；不启动 GUI/不联网）
> 背景：M5-V 线已具备四非地图类别 120/120 live（Inkscape/Scribus/Blender/GIMP，150 步，均 127,009 参数像素策略 + 外部校验）、M416 本地前向成本测量、M426 跨类别零样本专用性边界、M428/M429 KiCad 第五候选 probe-ok/calib-ok 边界。本步最终只读核验所有关键证据文件存在、`check_status_numbers.py` 通过，并输出紧凑声明/边界摘要。
> `moves:` M5-V 最终核验：确认四类别 120/120 live + 成本 + 边界的证据文件与状态/报告一致可追溯。
> `expected_delta:` 只读检查关键文件存在（`results/paper/M5_REAL_GUI_REPORT.md`、`GOAL_MILESTONES.md`、`AUTONOMY_STATE.json`、`check_status_numbers.py`；四类别数据 manifest（Inkscape v5、Scribus v1、Blender v1、GIMP v1）；四类别策略检查点（policy_single_head_v7_m396.pt、policy_scribus_v1_m405.pt、policy_blender_v1_m412.pt、policy_gimp_v1_m421.pt）；关键结果 JSON（m396/m397/m398/m399/m404/m405/m406/m407/m408/m411/m412/m413/m414/m415/m416/m420/m421/m422/m423/m424/m426/m428/m429）；关键脚本）；运行 `check_status_numbers.py`；读取状态 `M5_V_main`（status/categories/total/cost_m416）与 M416/M426/M428/M429 摘要；保存 `results/computer_use/m431_final_verification.json` + `M431_RESULTS.md`；**判定 verification-ok = 所有关键文件存在 + check_status_numbers 通过 + 摘要数值与状态一致**；0 训练/0 采集。
> `stop_rule:` 一次只读核验 ≤5 分钟，0 训练/0 采集；仅读取文件并写结果/状态；不启动 GUI/不联网/不改数据；运行 check_status_numbers；不重训 Florence。

## 1. 判定（锁定）
- **verification-ok**：关键文件全部存在 + `check_status_numbers.py` 通过 + 摘要数值与状态/JSON 一致；
- **fail**：任一关键文件缺失或校验失败。

## 2. 边界
- 仅只读核验/摘要；无新实验/采集/训练；不重训 Florence。
