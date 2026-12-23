# M507 结果：Scribus 右侧修复检查点 live 复测 **507-live-ok**——same seed31 20 任务 **20/20 strong（30 步，254.5s）**，M498 的 2 失败（task13 209→221 1 步 exact；task18 212→234 2 步 exact）均修复；合并 best-checkpoint live 达 **120/120**

> 日期：2026-12-23（今日训练 6.78/600 分钟；采集 3 cap null）　预注册：`M507_PREREG.md`（507-live-ok = 20 任务全部跑完并保存 JSON）
> 成本：**0 训练、0 采集**（仅 live 复测；254.5s ≈ 4.24 分钟，每任务 12.7s）。

---

## 1. 结果（`experiments/computer_use/m507_scribus_right_live_eval.py`；仅替换检查点为 M506 `policy_scribus_right_v1_m506.pt`，其余同 M498：seed31 20 任务、同协议/排除对）

| 指标 | M498（旧 M451 bs64） | **M507（新 M506 组合数据）** |
|---|---:|---:|
| success / n | 18 / 20 | **20 / 20** |
| verdict（脚本） | strong（阈值） | **strong** |
| total_steps | 43 | **30** |
| 墙钟 | 324.2s | **254.5s**（每任务 12.7s） |
| restored/resets/selection | ok | ok（20/20） |
| remaining_pids | [] | [] |
| QGIS canonical | ok | **ok**（运行后只读复核 scale 318059.1985124024 / extent 精确；无残留进程） |

- **失败任务修复明细**：task13（209→221）1 步直达 221（err 0.0）；task18（212→234）2 步 212→227→234（err 0.0）；其余 18 任务全部成功（0 误差为主）。
- **合并 best-checkpoint live**：此前 M498 后 118/120（Scribus 28/30）→ 现在 **120/120（Inkscape 30/30、Scribus 30/30、Blender 30/30、GIMP 30/30）**；与 v1 检查点 120/120（150 步）合计双套 120/120 证据（best 总步数 61+119 中 Scribus 更新为 30 步；新合计 180-43+30=167 步）。
- 判定 **507-live-ok**：20/20 任务跑完并保存 `results/computer_use/m507_scribus_right_live_eval.json`。
- **结论**：M502 诊断（x>203 域外外推）→ M505 采集右侧数据 → M506 组合训练离线修复 → M507 live 在**完全相同的 20 个任务**上 18/20→**20/20**（失败任务均 0 误差修复），且 QGIS/清理干净；Scribus P2 残余失败已闭环（单类别 n=20 仍属小样本；其他边界不变）。

## 2. 边界

- 仅 Scribus 一个类别；同 seed31 20 任务（M498 原任务）；新策略训练含右侧 15 任务（该数据非新留出）；0 训练/0 采集；不宣称其他类别/任务模板泛化。

## 3. 下一步（`M508`：M507 收口——报告 §6.2.13 + §1 摘要/M5-16 行（best live 120/120）+ M486 P2 更新；只读文档；0 训练/0 采集）

- 预注册草案：只读在 `M5_REAL_GUI_REPORT.md` §6.2 增加 §6.2.13“Scribus 域外修复闭环（M502→M505→M506→M507）”：诊断（旧右 x>203 exact 0.267/x_MAE 6.60）→采集 15 任务→训练 280.87s→离线新右 exact 1.0/x_MAE 0.022→live seed31 20/20（task13/18 exact 修复）；更新 §1 摘要（best live 120/120；Scribus 30/30）与 M5-16 行；更新 `M486_CLAIM_GAP_ANALYSIS.md` §5 P2 状态（Scribus 失败已修复；剩余边界单模板/跨类/旋转/KiCad/FreeCAD/QGIS/seed 小样本）；changelog v2.53；GOAL v2.25；写 `results/computer_use/M508_RESULTS.md`；**判定 508-ok = 文档更新且 check_status_numbers 通过**；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M507：Scribus 修复检查点 live 复测 **507-live-ok**（seed31 20/20 strong、30 步、254.5s；task13/18 均 0 误差修复；合并 best live 120/120；QGIS canonical ok/无残留；0 训练/0 采集）；下一步 M508 收口 |
