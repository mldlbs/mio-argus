# M488 结果：同任务大 VLM 零样本基线 **488-measurement-ok**——Qwen3-VL-8B-Instruct 4-bit 在 M5-V 16 对留出对上 dose exact 1/16（0.0625）、hit±1 2/16（0.125）、MAE 13.0 键；对照 127k 像素策略（同模板离线 exact 0.7–1.0）差距巨大

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2 cap null）　预注册：`M488_PREREG.md`（488-measurement-ok = 4 类别 × 4 对全部推理并保存 JSON）
> 成本：**0 训练、0 采集**（blocking-instrument 离线推理；总 37.2s，模型加载 19.1s，显存 alloc 6.4GB）。

---

## 1. 结果（模型 `Qwen/Qwen3-VL-8B-Instruct` 4-bit nf4 bitsandbytes，transformers 5.15.1（系统 Python），本地离线 `TRANSFORMERS_OFFLINE=1`；M5-V 四类别各 4 个固定留出 task%5==0 配对（PNG + target 原生单位 + step/键信息）；prompt 描述应用/目标/每键步长/±max_keys 截断，**零样本**要求输出整数 dose；解析整数后按 max_keys 截断；对照 127k 策略离线参考）

| 类别 | n | 有效 | invalid | dose exact | hit±1 | MAE（键） | 127k 策略同模板离线参考（本轮同留出/前序） |
|---|---:|---:|---:|---:|---:|---:|---|
| Inkscape v7 | 4 | 4 | 0 | 0.0000 | 0.0000 | 18.50 | dense+wd01 折0 1.9165 SVG/exact 0.6977/near 0.625（best 检查点） |
| Scribus v1 | 4 | 4 | 0 | 0.2500 | 0.2500 | 15.50 | 折0 0.0931/exact 1.0/near 1.0（best 检查点） |
| Blender v1 | 4 | 4 | 0 | 0.0000 | 0.2500 | 3.75 | 折0 0.0003/exact 1.0/near 1.0 |
| GIMP v1 | 4 | 4 | 0 | 0.0000 | 0.0000 | 14.25 | 折0 0.0714–0.1260/exact 0.94–1.0/near 0.90–1.0 |
| **合计** | **16** | **16** | **0** | **0.0625 (1/16)** | **0.1250 (2/16)** | **13.00** | — |

- 逐对（true → pred）：Inkscape −5→−15、15→−15、−5→−1、15→−15；Scribus −15→−15、−9→−15、15→−15、11→−15；Blender 4→3、2→−2、−3→2、4→−1；GIMP 15→−15、5→−15、−8→−12、−15→−12（只有 Scribus 第 1 对完全命中；模型大量输出 ±max_keys 端点，未能从截图推断当前 x 与步长映射）。
- 推理耗时：每对 0.39–1.66s（加载 19.1s）；无 invalid 输出（16/16 解析到整数）。
- **判定 488-measurement-ok**：16 对全部推理并保存 JSON（`results/computer_use/m488_vlm_same_task_baseline.json`）。
- **结论**：
  - 同任务零样本下 **8B 级通用 VLM（Qwen3-VL-8B 4-bit）几乎不会做该数值控制**（dose exact 6.25%、hit±1 12.5%、MAE 13 键），与 127k 专用像素策略（exact 0.70–1.0、near 0.63–1.0）形成巨大差距；
  - **重要口径/边界**：零样本 prompt **未给像素→原生单位标定**（127k 策略从数据中学习该映射），且截图 392×248、无坐标刻度；因此该结果是“无标定同任务零样本基线”，与 QGIS 线 8B screenshot-only 对照（51/175 vs 97.71%）同类；不能外推为“10¹⁰ 通用模型能力上限”（未测 10¹⁰ 级、未给 few-shot/标定）；
  - 已补上 M486 缺口 P0 的**第一步**（同任务 8B 级大 VLM 零样本基线），10¹⁰ 级/给标定 few-shot 基线仍为后续可选。
- 环境备注：M487 查的是 audit_env（transformers 4.51.3 无 Qwen3VL 类→首次运行 ImportError）；实际可用系统 Python（transformers 5.15.1 有 Qwen3VLForConditionalGeneration，torch 2.11.0+cu128/bitsandbytes 0.50.2/accelerate 1.15.0），改用它成功运行；M487 结论 feasible 正确但 env 指认需更正。

## 2. 边界

- 零样本、无像素→单位标定提示；16 对小样本；单一 8B 级模型（4-bit）；离线本地；0 训练/0 采集；不声明 10¹⁰ 级或 few-shot 结论。

## 3. 下一步（`M489`：M488 结果收口——报告 §6.2.9 + M486 缺口分析更新（P0 第一步完成、口径边界）；只读文档；0 训练/0 采集）

- 预注册草案：只读更新 `M5_REAL_GUI_REPORT.md` §6.2 增加 6.2.9“同任务大 VLM 零样本基线（M488）”：Qwen3-VL-8B-Instruct 4-bit 16 对 M5-V 留出对，dose exact 1/16=0.0625、hit±1 2/16=0.125、MAE 13.0 键（Inkscape 18.5、Scribus 15.5、Blender 3.75、GIMP 14.25 键），对照 127k 策略；边界：零样本无像素→单位标定、8B 级非 10¹⁰、16 对、单模型；并更新 `M486_CLAIM_GAP_ANALYSIS.md` 标记 P0 第一步完成/剩余（10¹⁰ 级与标定 few-shot）；changelog v2.33；GOAL v2.05；写 `results/computer_use/M489_RESULTS.md`；**判定 489-ok = 报告/分析文档更新且 check_status_numbers 通过**；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M488：同任务大 VLM 零样本基线 **488-measurement-ok**（Qwen3-VL-8B-Instruct 4-bit，16 对 M5-V 留出对；dose exact 1/16=0.0625、hit±1 2/16=0.125、MAE 13.0 键；Inkscape 18.5/Scribus 15.5/Blender 3.75/GIMP 14.25；对照 127k 策略差距巨大；零样本无标定边界；总 37.2s；0 训练/0 采集）；下一步 M489 收口 |
