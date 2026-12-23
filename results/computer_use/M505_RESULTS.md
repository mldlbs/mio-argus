# M505 结果：Scribus 右侧域外修复数据采集 **505-collect-ok**——15/15 有效新任务（seed55，start 190–232，x_before 178–230，15 步 >203）、22 步/22 唯一 PNG、dx_bad 0、无残留、QGIS canonical ok；189.3s；0 训练 / 1 采集会话

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2→3，cap null）　预注册：`M505_PREREG.md`（505-collect-ok = 15/15 有效 + dx/PNG/dup 干净 + 无残留 + QGIS canonical ok）
> 成本：**0 训练**、1 次采集会话（189.3s = 3.15 分钟，≤30 分钟 stop_rule）。

---

## 1. 结果（从 m404 协议适配：`experiments/computer_use/m505_scribus_right_collection.py`；seed55、15 任务、start_x 190–232、target 12–236、1.0 pt/键、±15/步、≤8 步；排除既有 `sprint3_scribus_v1` (start,target) 对；数据写入 `artifacts/computer_use/m5v/sprint4_scribus_right_v1/`，gitignored）

| 指标 | 结果 |
|---|---|
| n_tasks / n_valid | 15 / **15**（collected-ok） |
| n_steps / n_pngs / n_unique_pngs | 22 / 22 / **22**（dup 0） |
| bad_png / dx_bad / label_mismatch | 0 / 0 / 0 |
| resets_ok / selection_ok | 15 / 15 |
| x_before 范围 | **178–230**（其中 **15 步 >203**，覆盖 M498 失败区间 209/212 与过冲区 223 附近） |
| starts | 193, 195, 202, 204, 209, 211, 213, 214, 216, 224, 226, 230 |
| remaining_pids | [] |
| QGIS canonical | ok（minimized/restored true；scale/extent 精确） |
| 墙钟 | 189.3s（3.15 分钟） |

- 判定 **505-collect-ok**：15/15 有效、dx/PNG/dup 干净、无残留 pid、QGIS canonical ok；JSON：`results/computer_use/m505_scribus_right_collection.json`；manifest：`artifacts/computer_use/m5v/sprint4_scribus_right_v1/manifest.json`。
- 采集任务示例（start→target）：195→183、209→201、209→217、214→236、224→194、230→216、204→182、226→206、193→175、195→217、202→190、216→226、211→205、216→230、213→189——覆盖右边界、past-target 与 +左向目标。

## 2. 边界

- 1 次采集会话（seed 生成；仅 Scribus；0 训练）；采集后 20 分钟内（防抖动）不做训练/采集；数据为 gitignored `artifacts/`。

## 3. 下一步（`M506`：Scribus 组合数据训练修复策略——原 30 任务 + 右侧 15 任务，同 best 配方；1 次训练；随后 M507 live 复测）

- 预注册草案：适配既有 m451/m405 训练脚本，用**原 sprint3_scribus_v1（30 tasks）+ 新 sprint4_scribus_right_v1（15 tasks）**合并数据集，同 dense 增广 + AdamW wd0.1 lr 3e-4 bs64 配方与 127,009 参数 `PixelPolicyInkscapeXOnly` 训练（CPU/GPU 约 1–3 分钟，1 次训练 run；记录训练秒/最终 loss/离线握持指标），保存 `artifacts/computer_use/m5v/sprint4_scribus_right_v1/policy_scribus_right_v1_m506.pt`；**判定 506-train-ok = 新检查点保存且离线验证（既有留出+右侧新任务）完成**；0 采集；随后 M507 在同 M498 20 个 live 任务（seed31）上复测比较 18/20→?；stop_rule 单次训练 ≤90 分钟、0 采集、不改既有结果 JSON、临时文件 artifacts/。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M505：Scribus 右侧数据采集 **505-collect-ok**（15/15 有效、22 步/22 唯一 PNG、x 178–230 含 15 步 >203、dx_bad 0、无残留、QGIS canonical ok；189.3s；0 训练/1 采集）；下一步 M506 组合训练 |
