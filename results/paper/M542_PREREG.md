# M542 预注册（H' Phase-0 只读诊断协议——纯截图通用反馈可用性 + leave-one-app-out 划分 + Phase-1 预算/模型候选；0 训练/0 采集/0 推理）

> 日期：2026-12-24（今日训练 0/600 分钟；采集 0、cap null；本步 **0 训练、0 采集、0 推理**，只读图像/JSON/统计；墙钟 ≤15 分钟）
> 背景：M541 纠偏后，新主问题 H' 要求 10⁷–10⁸ 参数策略在 **仅截图输入 + 通用反馈 + leave-one-app-out** 下评测；在投入采集/训练预算前，本步只用既有 4 类数据（392×248 PNG + manifest）做 Phase-0 只读诊断：①单一通用视觉准则（饱和/前景连通块检测，**不调用每应用 headless parser**）在各应用截图上能否定位可动对象（检测率、与记录 x_before 的单调相关性、归一化位置）；②通用截屏差分（相邻 step PNG 均值绝对差）在 dx 已知的相邻帧上检测“状态变化”的可分性；③明确 leave-one-app-out 划分（如留出 GIMP，训练仅 Inkscape/Scribus/Blender）与应用/单位差异表；④Phase-1 最小采集/训练预算与 10⁷–10⁸ 参数模型候选；如实记录通用反馈的缺口（无 undo 后截图→可逆性无法在既有帧直接验证）。
> `moves:` 主线纠偏：H' Phase-0 只读协议/统计（0 采集、0 训练）。
> `expected_delta:` `experiments/computer_use/m542_phase0_generic_feedback_audit.py` + `results/computer_use/m542_phase0_generic_feedback_audit.json` + `M542_RESULTS.md`：四应用通用对象检测率/位置单调性统计、相邻帧差分可分性 n/统计、leave-one-app-out 表（留出 GIMP）、Phase-1 预算/模型候选表、缺口边界；**判定 542-ok = 审计统计与诊断协议写入且 check_status_numbers 通过**；0 训练/0 采集/0 推理。
> `stop_rule:` 只读图像/JSON/统计（0 训练、0 采集、不加载模型/不推理、不启动应用）；不改既有结果 JSON；≤15 分钟。

## 1. 判定（锁定）
- **542-ok**：Phase-0 审计 JSON/MD + 通用反馈判定统计 + leave-one-app-out 划分 + Phase-1 预算/模型候选 + 缺口边界 + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法读取数据。

## 2. 边界
- 只读诊断；通用检测/差分仅用于评估反馈可用性，不宣称已解决任意界面；不启动训练/采集/大模型。
