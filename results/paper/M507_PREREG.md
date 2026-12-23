# M507 预注册（Scribus 组合数据修复检查点 live 复测——同 M498 seed31 20 任务；0 训练/0 采集）

> 日期：2026-12-23（今日训练 6.78/600 分钟；采集 3、cap null；本步 **0 训练、0 采集**，仅 live 验证；墙钟 ≤20 分钟。）
> 背景：M506 离线证明组合数据（原 30 + 右侧 15 任务）训练的新检查点 `policy_scribus_right_v1_m506.pt` 在右侧 x>203 步骤 exact 1.0/x_MAE 0.022（旧检查点 exact 0.267/x_MAE 6.60），原留出仍 exact 1.0；本步用同 M498 的 seed31、同 20 任务（含失败任务 13 209→221、18 212→234）与同协议 live 复测，仅替换检查点与输出路径（`experiments/computer_use/m507_scribus_right_live_eval.py`）。
> `moves:` 主命题 P2 修复验证：Scribus 组合数据 127k 策略同 20 任务 live 复测（0 采集/0 训练）。
> `expected_delta:` 写出 `results/computer_use/m507_scribus_right_live_eval.json` + `M507_RESULTS.md`：success/20（对照 M498 18/20）、步数/final_err/墙钟、残留 pid、QGIS canonical；**判定 507-live-ok = 20 任务全部跑完并保存 JSON（失败如实记录）**；0 训练/0 采集。
> `stop_rule:` ≤20 分钟 live；0 训练/0 采集；临时文件仅 `artifacts/computer_use/m5v/`；仅终止自有 Scribus pid；QGIS canonical 恢复/核验；不重训 Florence；中断保存部分 JSON。

## 1. 判定（锁定）
- **507-live-ok**：20 任务全部跑完 + JSON 保存（success 如实记录）；
- **partial**：部分完成；**fail**：无法执行。

## 2. 边界
- 仅替换检查点，其余协议/任务与 M498 相同；20 任务仍小样本；不宣称成功修复直到结果出来；live 0 采集不保存截图。
