# M498 预注册（best 检查点 live 扩样——四类各 20 个新任务，合计 80 新 live 任务；0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，仅 live 验证；墙钟预计 ~36 分钟，≤45 分钟；单次 ≤90 分钟）
> 背景：M486 P2 缺口指出 best 检查点 live 样本仅每类 1×10（共 40/40）；M497 推荐选项 A 扩 live 样本。本步用 M454/M455/M457/M458 原协议/检查点，每类用**新 seed** 生成 **20 个未见任务**（并排除所有既有 collection manifest 与既往 live JSON 的 (start,target) 对），live 记录成功/步数/误差/墙钟。
> 脚本（从 M454/M455/M457/M458 适配）：`experiments/computer_use/m498_scribus_best_live_expansion.py`（seed31）、`m498_inkscape_best_live_expansion.py`（seed4272）、`m498_blender_best_live_expansion.py`（seed37）、`m498_gimp_best_live_expansion.py`（seed41）；每类输出 `results/computer_use/m498_<cat>_best_live_expansion.json`。
> `moves:` 主命题 P2：best 检查点 live 扩样 40→120 任务（四类别 × 新增 20 任务，0 采集/0 训练）。
> `expected_delta:` 80 个新 live 任务结果（每类 20）：每类 success/20、步数、final_err、墙钟、剩余进程=0、QGIS canonical 恢复；合并 best live 总样本 120；JSON+MD；**判定 498-live-expansion-ok = 4 类×20 任务全部跑完并各保存 JSON（失败如实记录）**；0 训练/0 采集。
> `stop_rule:` ≤45 分钟 live（单次 ≤90 分钟）；0 训练/0 采集；临时文件仅 `artifacts/computer_use/m5v/`；仅终止自有应用 pid；QGIS canonical 恢复并核验；不重训 Florence；若某类中断/超时则保存已完成部分并拆到 M499 继续。

## 1. 判定（锁定）
- **498-live-expansion-ok**：四类各 20 新 live 任务全部执行并写出 JSON（success 如实记录；restored/残留/ QGIS canonical 检查写入）；
- **partial**：完成 1–3 类；**fail**：无法执行。

## 2. 边界
- 新任务 seed 与既有 collection/live 对不重叠；live 仅验证（不保存截图/数据，0 采集）；每类 n=20 仍属小样本；同模板同策略。
