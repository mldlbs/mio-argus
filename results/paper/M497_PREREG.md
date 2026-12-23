# M497 预注册（P2 泛化选项只读评审——AUTONOMY §9.1 目标闸门复核 + 选项表/推荐；只读；0 训练/0 采集/0 推理）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，只读文档/分析；墙钟 ≤10 分钟）
> 背景：P0（同任务 VLM 基线 M488/M490）、P1（端到端成本 M492）、P3（诚实口径摘要 M495）已收口；M486 缺口分析中 **P2 泛化扩样**仍开放（live 小样本 40 best/120 v1；单模板；无跨类零样本；旋转残余；KiCad 仅 probe；FreeCAD blocker；QGIS cross-extent frozen）。本步只读盘点可行 P2 选项并推荐下一动作。
> `moves:` 主命题 P2 规划：只读盘点/排序泛化选项（扩 live 样本 / 新任务类型 probe / 更公平 VLM 标定基线 / 跨类测试 / 论文收尾）；0 采集。
> `expected_delta:` 写出 `results/paper/M497_PREREG.md` + `results/computer_use/M497_RESULTS.md`：目标记分板摘要 + P2 选项表（成本/预算/live 风险/预期证据增益/判定）+ 推荐下一步（拟 M498：best 检查点在剩余 20 tasks/类别上扩 live，0 训练/0 采集；可选 D 显式标定 VLM 基线）；**判定 497-ok = 选项表 + 推荐写入且 check_status_numbers 通过**；0 训练/0 采集/0 推理。
> `stop_rule:` 只读文档/分析（0 训练、0 采集、不加载模型、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **497-ok**：选项表 + 推荐写入、check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读选项评审；0 训练/0 采集/0 推理。
