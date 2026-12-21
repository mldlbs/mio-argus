# M426 预注册（四类别 127k 像素策略跨类别零样本泛化探针；blocking-instrument；0 训练/0 采集）

> 日期：2026-12-21（今日训练 3.1/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**）；离线 ≤10 分钟
> 背景：M5-V 已有四个非地图类别各 30/30 live（Inkscape/Scribus/Blender/GIMP = 120/120），策略均 127,009 参数 single-head 但分别训练。研究声明可证伪性：本步 offline inference only 测试各策略在**其它类别**真实 392×248 截图上的零样本 x 预测误差，判断策略是类别专用还是存在共享像素表示。
> `moves:` 研究声明可证伪性：四类别 127k 像素策略跨类别零样本泛化矩阵（是否类别专用）。
> `expected_delta:` 加载四个检查点（Inkscape M396 x_norm400 step2.0 max_keys15；Scribus M405 x_norm400 step1.0 max_keys15；Blender M412 x_norm20 step1.0 max_units8；GIMP M421 x_norm400 step1.0 max_keys15）与各自 manifest 前 8 个有效步骤 PNG（392×248）+ 真值 x_before/target_x；对每个 (policy, target_category) 前向 pred_x=model(img,target_x/x_norm)*x_norm；计算：x MAE（目标类别原生单位）、归一化 x MAE（除以目标类别 x 范围：Inkscape 200、Scribus 204、Blender 16、GIMP 204）、dose exact/hit±1（按该 policy 的 step/max_keys 公式对目标 target 计算）、零动作/越界比例；同时计算各策略同类别（within-category）同 8 张截图基线对照；输出 4×4 矩阵 JSON + 摘要 MD；**判定（仅报告，blocking-instrument）：measurement-ok = 4×4 矩阵与 within 基线全部产出；结论按实际数值（跨类别显著退化则记类别专用）**；0 训练/0 采集；不联网、不启动 GUI；保存 `results/computer_use/m426_cross_category_generalization.json` + `M426_RESULTS.md`。
> `stop_rule:` 一次离线探针 ≤10 分钟，0 训练/0 采集；仅使用既有检查点/manifest/PNG；不启动 GUI/不联网/不改数据；保存结果；不重训 Florence。

## 1. 判定（锁定）
- **measurement-ok**：4×4 跨类别矩阵 + 四类别 within 基线全部产出并保存；
- **fail**：检查点/数据缺失或推理异常。

## 2. 边界
- 仅离线零样本推理探针；0 训练/0 采集；不宣称 live/成本；不重训 Florence。
