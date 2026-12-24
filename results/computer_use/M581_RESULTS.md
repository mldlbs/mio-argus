# M581 结果：M580 收口 + H' Phase-2 学习策略边界总结 **581-ok**——报告 §6.3.11 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-25（今日训练 6 次/72.62 分钟 cap 600；采集 6 cap null）　预注册：`M581_PREREG.md`（581-ok = 文档更新且 check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.11：M574（13.7M 池化）vs M578（33.9M siamese 塌缩）vs M580（34.1M V2 域外过拟合）GIMP 留出对照表——M574 视觉 1.015 px/4.77 键/≤1 键 4/20=0.20/clamp MAE 3.55 为最佳学习；M578 塌缩 2.85 px/13.54/0；M580 V2 训练正常（loss 13.09→0.125；训练应用 0.578–1.378 px）但 GIMP 输出恒定 d_pred≈−0.029 → 11.07 px/53.19 键/≤1 键 0/clamp MAE 13.9；并给出 Phase-2 学习策略总账（A 数据规模 129→253→387 收益递减/非单调；B 表示差异次要；架构空间化失败；C 手工通用反馈 18/20 非学习；D 本地 VLM 8B 1/20；E 10¹⁰ 未测）与结论：当前配置 H' 学习策略不被支持，瓶颈指向预训练视觉表征缺失/跨应用外观多样性不足。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M580–M581 空间架构负结果 + Phase-2 学习策略 verdict + 剩余方向（预训练骨干/10⁸ 级模型 或 外观/布局/颜色/尺寸多样性采集，需新预注册）。
- `GOAL_MILESTONES.md` v2.99；报告 changelog v3.26；判定 **581-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理。

## 3. 下一步（`M582`：下一阶段路线只读可行性扫描——本地可用的预训练视觉骨干缓存（torchvision/timm/HF）与外观多样性采集脚本扩展可行性；0 训练/0 采集/不启动应用）

- 预注册草案：实现 `experiments/computer_use/m582_next_route_feasibility_scan.py`（只读）：①扫描本地可用预训练视觉模型缓存（`C:\Users\gf191\.cache\torch\hub\checkpoints`、`~/.cache/huggingface/hub`、已安装 timm/torchvision 版本与离线权重是否存在）及网络可用性（不下载）；②只读检查现有采集脚本（m545/m547/m549 Task A）对**外观多样性**（对象颜色/尺寸、背景色、位置范围）参数化可行性（记录对象检测依赖固定红/品红/饱和色的位置与改动点）；③汇总为 next-route 候选（A：离线可用预训练骨干微调；B：修改采集生成器做外观多样性+新 seed 采集；C：若都不可行则记录边界）；输出 `results/computer_use/m582_next_route_feasibility_scan.json` + `M582_RESULTS.md`；判定 **582-ok = 扫描 JSON + 文档 + check_status_numbers 通过**；0 训练/0 采集/不启动应用。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M581：M580 收口 + Phase-2 学习策略总结 **581-ok**（报告 §6.3.11 + M486 §8 + GOAL v2.99 + changelog v3.26；只读；0 训练/0 采集） |
