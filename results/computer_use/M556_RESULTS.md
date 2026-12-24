# M556 结果：M555 延长训练收口 **556-ok**——报告 §6.3.2 对照表 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-24（今日训练 6.36/600 分钟；采集 4 cap null）　预注册：`M556_PREREG.md`（556-ok = 文档更新且 check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.2：M553(80ep) vs M555(400ep) 对照表（GPU 64.64s→316.75s；loss 0.0222→0.0060；GIMP 留出 exact 0→0.10、hit±1 0→0.25、MAE 10.4→6.95（零 dose 11.4）；训练应用 Inkscape 0.45/0.75/0.80、Scribus 0.40/0.65/1.10、Blender 0.05/0.45/1.70）；结论：欠拟合部分改善但跨应用留出仍弱（数据规模 129/跨应用外观单位差异），不再超参搜索，仍不支持 H'。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 H' 状态追加 M555/M556 结果与剩余项（M557 同协议 Qwen3-VL-8B GIMP 留出对照、GIMP live 留出、更大数据/新任务族、10¹⁰ 未测）。
- `GOAL_MILESTONES.md` v2.73；报告 changelog v3.01；判定 **556-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理。

## 3. 下一步（M557）
- 同协议 Qwen3-VL-8B-Instruct 4-bit（系统 Python，TRANSFORMERS_OFFLINE=1）在留出 GIMP 20 任务上：输入 = current pre 截图 + target_template 截图（392×248），提示只描述“将对象移动到与目标模板一致，右/左方向键，输出有符号整数按键数，±15 内”，不提供应用 ID/数字坐标/单位；解析整数；计算 dose exact/hit±1/MAE 与零 dose 11.4 及 M555（2/20/6.95）对比；0 训练/0 采集；blocking-instrument 离线离线推理。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M556：M555 延长训练收口 **556-ok**（报告 §6.3.2 + M486 §8 + GOAL v2.73 + changelog v3.01；只读；0 训练/0 采集） |
