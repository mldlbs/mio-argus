# M498 结果：best 检查点 live 扩样 **498-live-expansion-ok**——四类各 20 新任务合计 **78/80**（Scribus 18/20，Inkscape/Blender/GIMP 各 20/20），总墙钟 2205.8s（36.8 分钟）；合并 best live = **118/120**（0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2 cap null）　预注册：`M498_PREREG.md`（498-live-expansion-ok = 四类各 20 新 live 任务全部执行并写出 JSON，失败如实记录）
> 成本：**0 训练、0 采集**（仅 live 验证；总 2205.8s ≈ 36.8 分钟，≤45 分钟 stop_rule）。

---

## 1. 结果（协议/检查点/种子与 M454/M455/M457/M458 相同，每类新 seed 生成 20 个未见任务，并排除既有 collection manifest 与既往 live JSON 的 (start,target) 对；live 结束各脚本核验 QGIS 恢复/QGIS canonical；之后独立复核 QGIS canonical ok、无残留进程）

| 类别 | best 检查点 | seed | n | 成功 | 步数 | 总墙钟 s | 每任务 s | 残留 pid | verdict（脚本） |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| Scribus v1 | M451 bs64（M455 同款） | 31 | 20 | **18** | 43 | 324.2 | 16.21 | [] | strong（脚本阈值） |
| Inkscape v7 | M451 bs32（M458 同款） | 4272 | 20 | **20** | 29 | 367.5 | 18.38 | [] | strong |
| Blender v1 | M447（M457 同款） | 37 | 20 | **20** | 21 | 709.1 | 35.46 | [] | strong |
| GIMP v1 | M450 s2（M454 同款） | 41 | 20 | **20** | 26 | 805.0 | 40.25 | [] | strong |
| **合计新增** | — | — | **80** | **78 (97.5%)** | **119** | **2205.8** | 27.57 | 全部 [] | — |

- **合并 best-checkpoint live 样本**：此前 40/40（每类 1×10，M454–M458）+ 本轮新增 78/80 = **118/120（98.33%）**：Inkscape **30/30**、Scribus **28/30**、Blender **30/30**、GIMP **30/30**；总步数 61+119=180。
- **失败明细（Scribus，诚实记录）**：task13（start 209→target 221）第 1 步到 223（err 2.0，TOL=1.0 未达标），之后策略连续预测向右 9/11/10/10/9/7/6 键，8 步上限到 285（err 64）；task18（start 212→target 234）第 1–8 步均预测 +15 键，8 步上限到 332（err 98）。两次失败都出现在**靠右边界目标（≥221）且策略在已越过目标后仍预测正 dose** 的情形——为真实失败，不掩盖；与 M455（seed13 10/10）相比提示 Scribus 策略在右边界/过冲恢复上不稳。
- 环境核验：四脚本 `restored_ok`/`resets_ok` 全 True、`remaining_pids` 全 []、`qgis_restored` 全 True；运行后只读复核 QGIS canonical（scale 318059.1985124024 / extent 精确）ok、无 Inkscape/Scribus/Blender/GIMP/pcbnew/FreeCAD/KiCad 残留进程。
- **判定 498-live-expansion-ok**：四类各 20 新 live 任务全部执行并写出 `results/computer_use/m498_<cat>_best_live_expansion.json`（4/4 JSON）。
- **结论**：best 检查点 live 从 40 扩到 120（新增 80），总体 118/120；三类别 20/20 复现，Scribus 18/20（2 次右边界失败）是诚实的泛化边界；前向/端到端口径不变。

## 2. 边界

- 每类新 20 任务（仍小样本；seed 生成、非人工新场景）；同模板/同策略/同协议；0 训练/0 采集；Scribus 2 失败与右边界/过冲恢复相关（仅观察，不宣称已诊断）。

## 3. 下一步（`M499`：M498 收口——报告 §6.2.11 + M5-16 行更新 + M486 P2 更新；只读文档；0 训练/0 采集）

- 预注册草案：只读在 `M5_REAL_GUI_REPORT.md` §6.2 增加 §6.2.11“best 检查点 live 扩样（M498）”：四类各 20 新任务 78/80（Scribus 18/20 含 2 失败明细；Inkscape/Blender/GIMP 20/20），合并 best live 118/120；总 36.8 分钟、0 训练/0 采集；更新 §1 摘要块与 M5-16 行；更新 `M486_CLAIM_GAP_ANALYSIS.md` §5 P2 状态（live 小样本部分缓解，剩余 2 失败/单模板/无跨类/旋转等）；changelog v2.44；GOAL v2.16；写 `results/computer_use/M499_RESULTS.md`；**判定 499-ok = 文档更新且 check_status_numbers 通过**；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M498：best 检查点 live 扩样 **498-live-expansion-ok**（四类各 20 新任务，78/80：Scribus 18/20 含 2 右边界失败、其余 20/20；总 36.8 分钟；合并 best live 118/120；0 训练/0 采集）；下一步 M499 收口 |
