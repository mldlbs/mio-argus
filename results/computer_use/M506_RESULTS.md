# M506 结果：Scribus 组合数据训练修复策略 **506-train-ok**——旧策略右侧 x_MAE 4.55（x>203 子集 6.60/exact 0.267）→ 新模型右侧全部 22 步 exact 1.0/x_MAE 0.021（x>203 15/15）；原留出 expanded 157 对 exact 1.0/x_MAE 0.111；训练 280.87s；0 采集

> 日期：2026-12-23（今日训练 2.1→6.78/600 分钟；采集 3 cap null）　预注册：`M506_PREREG.md`（506-train-ok = 检查点保存且离线评估（原留出 + 右侧）写出）
> 成本：**0 采集**、1 次训练 run（280.87s = 4.68 分钟，GPU；总 284.3s）。

---

## 1. 结果（`experiments/computer_use/m506_scribus_right_train.py`；数据：原 `sprint3_scribus_v1` 30 任务 + 新 `sprint4_scribus_right_v1` 15 任务；dense 增广、目标边界 [12,236]、AdamW wd0.1 lr3e-4 bs64 400 epochs seed0 clip5；127,009 参数 `PixelPolicyInkscapeXOnly`；训练对 1714（orig 1100 + right 614），原留出 val 157 对；最终 loss 0.00001）

| 评估子集 | 模型 | n | x 偏差均值 | x_MAE | dose exact | hit±1 | MAE（键） |
|---|---|---:|---:|---:|---:|---:|---:|
| 原留出 expanded pairs（task%5==0） | **新 M506** | 157 | — | **0.111** | **1.000** | 1.000 | — (near exact 1.0, no-op P/R 1.0/1.0) |
| 原 46 步（orig target） | 新 M506 | 46 | −0.019 | 0.041 | 1.000 | 1.000 | 0.000 |
| 右侧 22 步（orig target） | **新 M506** | 22 | −0.006 | **0.021** | **1.000** | 1.000 | 0.000 |
| 右侧 x>203 子集 | **新 M506** | 15 | −0.009 | **0.022** | **1.000** | 1.000 | 0.000 |
| 右侧 22 步（orig target） | 旧 M451 bs64 | 22 | −4.452 | **4.549** | 0.500 | 0.545 | 2.591 |
| 右侧 x>203 子集 | 旧 M451 bs64 | 15 | −6.601 | **6.601** | **0.267** | 0.333 | 3.800 |

- **关键对照（验证 M502 诊断）**：旧 best 策略在右侧数据上真的有严重域外偏差——右 22 步 x_MAE 4.55、exact 0.50；其中 x>203 的 15 步 x_MAE **6.60**、exact 0.267、MAE 3.8 键（系统低估 x，bias −6.60）；新 M506 模型在全部右侧 22 步（含 15 步 >203）精确 1.0、x_MAE 0.02，同时原留出 157 对保持 exact 1.0/x_MAE 0.111。
- 新检查点：`artifacts/computer_use/m5v/sprint4_scribus_right_v1/policy_scribus_right_v1_m506.pt`（127,009 参数）。
- 判定 **506-train-ok**：检查点保存且离线评估（原留出 + 右侧含 >203 子集）写入 `results/computer_use/m506_scribus_right_train.json`。
- **结论**：离线层面“加右侧数据+扩展目标边界”完全修复旧策略的 x>203 域外偏差且不损害原分布（原留出仍 exact 1.0）；**最终成立与否看 M507 live 复测同 M498 Scribus seed31 20 任务（旧 18/20）**。

## 2. 边界

- 1 次训练 run（0 采集）；右侧 15 任务全部作训练（非新留出）；离线指标仅参考；旧检查点对照用同一右侧数据（该数据未见旧模型）；最终 live 复测待 M507；127k 级非 10⁸。

## 3. 下一步（`M507`：Scribus 新检查点 live 复测——同 M498 seed31 20 任务；0 训练/0 采集）

- 预注册草案：复制 `m498_scribus_best_live_expansion.py` 为 `m507_scribus_right_live_eval.py`，仅替换检查点为 `policy_scribus_right_v1_m506.pt`、输出 `results/computer_use/m507_scribus_right_live_eval.json`，同 seed31 20 任务（与 M498 完全同任务，直接比较 18/20→?）；0 训练/0 采集；预计 ~5–6 分钟；判定 **507-live-ok = 20 任务全部跑完并保存 JSON**；记录成功数/步数/误差/墙钟/残留/QGIS canonical；若达到 20/20 则记录残余修复证据，若仍失败如实记录。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M506：Scribus 组合数据训练 **506-train-ok**（旧模型右侧 x>203 x_MAE 6.60/exact 0.267→新模型 22/22 exact 1.0/x_MAE 0.021；原留出 157 对 exact 1.0/x_MAE 0.111；训练 280.87s；0 采集）；下一步 M507 live 复测 |
