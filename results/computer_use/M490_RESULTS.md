# M490 结果：同任务大 VLM few-shot（每类 2 worked examples）基线 **490-measurement-ok**——仍仅 dose exact 1/16（0.0625）、hit±1 2/16（0.125）、MAE 14.56 键（零样本 M488 为 13.0）；few-shot 未改善，差距不是简单缺示例

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2 cap null）　预注册：`M490_PREREG.md`（490-measurement-ok = 16 对全部推理并保存 JSON）
> 成本：**0 训练、0 采集**（blocking-instrument 离线推理；总 43.2s，模型加载 16.8s）。

---

## 1. 结果（模型/16 对同 M488：`Qwen/Qwen3-VL-8B-Instruct` 4-bit，系统 Python transformers 5.15.1；每类别附 **2 个 worked examples**（来自非留出 task%5!=0：截图 + 文字说明 current x / target / step / 正确整数 dose 与公式），再问同一留出 query；解析整数并 ±max_keys 截断）

| 类别 | n | dose exact | hit±1 | MAE（键） | M488 零样本 MAE（键） |
|---|---:|---:|---:|---:|---:|
| Inkscape v7 | 4 | 0.0000 | 0.0000 | 20.00 | 18.50 |
| Scribus v1 | 4 | 0.2500 | 0.2500 | 15.50 | 15.50 |
| Blender v1 | 4 | 0.0000 | 0.2500 | 6.25 | 3.75 |
| GIMP v1 | 4 | 0.0000 | 0.0000 | 16.50 | 14.25 |
| **合计** | **16** | **0.0625 (1/16)** | **0.1250 (2/16)** | **14.5625** | **13.00** |

- 逐对：Inkscape 全 −15；Scribus −15/−15/−15/−15（命中 −15 那对）；Blender −7/−5/−2/−2；GIMP −15/−15/−15/−6。模型仍大量输出 −15/max_keys 端点，未利用示例中的坐标映射。
- 判定 **490-measurement-ok**：16/16 有效解析，JSON 保存（`results/computer_use/m490_vlm_calibrated_baseline.json`）。
- **结论**：给每类 2 个 worked examples（含截图+正确 dose）**未改善** Qwen3-VL-8B 8B 级零/few-shot 数值控制（exact/hit±1 相同，MAE 略升 13.0→14.56）——差距不是简单缺示例/提示；提示中未给显式像素→单位标定公式（示例需要模型从截图推断映射），因此仍属零/少样本基线，非 10¹⁰ 级能力上限。
- 耗时 43.2s（加载 16.8s，单对 0.74–1.87s）。

## 2. 边界

- 每类 2 例 in-context few-shot（未权重微调）；示例/查询均 392×248；8B 级 4-bit 单模型；16 对；0 训练/0 采集；不宣称 10¹⁰ 级。

## 3. 下一步（`M491`：M490 收口——报告 §6.2.9 追加 few-shot 对照行 + M486 更新；只读文档；0 训练/0 采集）

- 预注册草案：只读在 `M5_REAL_GUI_REPORT.md` §6.2.9 追加 M490 few-shot 对照（同 16 对，每类 2 例：exact 0.0625、hit±1 0.125、MAE 14.56 vs 零样本 13.0；未改善）；更新 `M486_CLAIM_GAP_ANALYSIS.md` §5 注明 few-shot 未改善、仍缺显式标定/10¹⁰ 级；changelog v2.35；GOAL v2.07；写 `results/computer_use/M491_RESULTS.md`；**判定 491-ok = 文档更新且 check_status_numbers 通过**；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M490：同任务 VLM few-shot 基线 **490-measurement-ok**（每类 2 worked examples；16 对 same；exact 0.0625、hit±1 0.125、MAE 14.56 vs 零样本 13.0；未改善；43.2s；0 训练/0 采集）；下一步 M491 收口 |
