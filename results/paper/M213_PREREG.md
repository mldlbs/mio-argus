# M213 预注册（更正版）：**真正独立的 55 行新鲜 QGIS 验证 + 同集 8B 4-bit 基线**（替代作废的 M212 63 行）

> 日期：2026-12-16（今日训练预算 32.2/600 分钟；0 采集）
> **必须先更正 M212**：M212 的 “63 新鲜行/63 图” 是**路径字符串未规范化造成的误判**——`m1d_val_frozen.json` 的 screenshot 是绝对路径，
> `audit_manifest.json` 的 image 是相对/绝对混用；按 `Path.resolve()` 规范化后 **63/63 张图都在 audit 216 张训练图内**（更广地说 val 的 70 张图全部在 audit 中）。
> 因此 M212 的独立验证结论**撤回**；它只是“见过图”的行预测（58.7% 不作泛化证据）。`M213` 改为真正的独立集。
> `expected_delta:` 在真正未参与任何训练/筛选的 **55 行真实 QGIS 新图**（来自未用 chain 的 `qgis/*/demo.json` 带 `target_rect` 的 click 行）上：
> ① 学生 M212 final（M208 coarse + M211 加权 S256/S512 + 0.75/0.25 blend，训练只用 1318 旧行）cascade hit；
> ② 同 55 行上跑缓存 Qwen3-VL-8B-Instruct 4-bit 零样本基线；
> 学生 cascade **≥40%** 为泛化 pass（30–40% partial，<30% fail 撤回真实 GUI 主张）；并直接报学生 vs 8B 同集差值。
> `stop_rule:` 一次学生推理 + 一次 8B 推理；不在这 55 行上训练/调权；若学生 <30%，停止 216/旧图上的 p 小调参并改收集全新数据/换模型；若 8B≥学生，如实修正“超过 8B”。
> 成本：0 采集；学生 3 头在旧 1318 行重训 ~20s + 55 行 3 视图特征 ~20s；8B 4-bit 55 行推理约 3–6 分钟（<90）；预算约 34/600 分钟。

## 1. 真正独立的新鲜集（55 行 / 55 张不同截图 / 20 条未用 chain）

扫描 `artifacts/computer_use_inloop/qgis/*/demo.json` 全部 2765 行：取 `action=="click"`、有非空 `target_rect`、screenshot 存在且
`Path.resolve()` 后**不在** `m1d_train`(798 图) / `audit_manifest`(216 图) / `m1d_val_frozen`(70 图) 的并集：
- **55 行/55 图**，来自 20 条 chain（w25_chain_t00–04、w25_r00–02、w26_v1_r00–02、w26_v2_r02、w26_v3_r00–02、w26_v4_r00–02、w27_r02、w27_r03）；
- 指令：`Click the combobox` 43 行、`Click the button` 12 行；GT `target_rect`（xyxy 屏幕坐标）按截图像素换算；
- 另有 152 行 fresh click 无 `target_rect`（`click the target control at (x,y)` 坐标任务）**排除**，不混入；
- 双重核对：resolve 后交集 0、文件名前缀/chain 均未在 train/audit/val 使用过（w27_r03 仅作为未用 data 出现在 2765 demo 中但排除已用图）。

## 2. 模型/基线（严格不改）

- 学生：沿用 M212 final 配方，仅在旧 1318 行（audit 216 教师 A1/GT 中心 + m1d_train 1102 GT）重训 coarse + 加权 S256 + 加权 S512（M208/M209/M210/M211 同 seed/超参/cache），
  在 55 行新图上做 coarse → 256/512 crop → 加权 pointer → 0.75/0.25 融合；报告 coarse / S256 / S512 / blend / hit_any、目标在 crop 内覆盖；
- 8B：本地缓存 `Qwen/Qwen3-VL-8B-Instruct` 4-bit（`slow_arm_server.py` 同 prompt/同原图 `side=0`/同 `0-1000` 输出约定，与 M2V2 QGIS 基线一致），
  同一 55 行逐行预测，落 `target_rect` 为 hit；记录 raw/px/latency/解析失败；
- 同集比较：两方法 same 55 rows；报 both/student_only/8b_only/neither；不跨集比 29.2% 或 62.5%。

## 3. 判据（锁定）

| 结果（55 行独立新鲜图） | 判定 |
|---|---|
| 学生 blend cascade **≥40%** | pass：在真正未见图上保留泛化信号（注意指令仅 2 类、任务较窄） |
| 学生 30–40% | partial：记录与 leaky 58.7% 的差，下一歩扩数据/改模型 |
| **<30%** | fail：撤回在 216 集/旧图上的真实 GUI 泛化主张，停止小调参，转新采集/更强模型 |
| **学生 vs 8B 同集** | 直接报告；学生更高且 ≥40% ⇒ 同集证据支持“学生超过 8B”；8B ≥ 学生 ⇒ 修正“超过 8B”措辞 |
| 8B 推理失败 | 记 blocker；仍报学生 55 行数字（独立验证部分），不伪造 8B |

## 4. 边界

- n=55（CI ±13pt）、单 QGIS、指令仅 `Click the button`/`Click the combobox`（非完整指令多样性）、全 click；与 audit 任务分布不同（audit 有 55 条指令）；结论仅限该子集；
- 8B 4-bit 零样本未调 prompt；学生用 GT/教师训练（不含 55 行）；非闭环、非跨软件；不可把 55 行当全部真实 GUI；
- M212 的 63 行结果保留为**leaky/seen-image**记录不删除，但不再作为泛化证据；M213 不使用那 63 行；
- 部署参数同 ~130.6M（~1.3×10⁸），超 1e8 记为边界。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-16 | v1.0-void | 原版 63 行 mask 因路径格式 bug 与 audit 全重叠，作废 |
| 2026-12-16 | v1.1（更正） | 改用 resolve 后 0 重叠的 55 新鲜图 + 同集 8B；学生 <30% 撤回真实 GUI 泛化，≥40% pass；同集对比决定“超过 8B”措辞 |
