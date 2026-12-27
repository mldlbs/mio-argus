# M663 结果：M662 学习型探测收口 + 预训练微调窗口计划 **663-ok**——报告 §6.3.35 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-27（今日训练 4/3 用户授权覆盖；采集 0 cap null）　预注册：`M663_PREREG.md`（663-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.35：M662 表（base fixed/LS 100%/100% vs learned 69.2% 总键 29.11；holdout fixed 59.4%/LS 48.2%/learned 59.2% 总键 32.70 vs 35.01/34.11、gain 误差 0.526；实现 7 特征→MLP 7→32→32→4 <3k 参数、4000 episodes 48.4s；验收未达 → 不跑 GIMP live，停止学习型探测路线；保留 M660 非学习 template_match+LS 19/20=0.95 与学习 five_12345 37/60=0.617）。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M662–M663 学习路线总账与剩余方向：M664 预注册窗口门控（00:00–07:00 或新授权）预训练视觉塔微调（Florence DaViT 90M <10⁸ + 轻量相关性/空间头；合成 base 5000 + 训练域 387/521；翻转等变增强+TTA；合成 holdout + GIMP seed60/61/62 离线；验收 holdout ≤0.25px、GIMP ≤0.15px/≤1 键 ≥0.70；未达则停止并记录边界；备选大模型教师/新任务族）。
- `GOAL_MILESTONES.md` v3.81；报告 changelog v3.108；判定 **663-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M664`：预训练视觉塔微调窗口门控计划——Florence DaViT 90M + 轻量相关性/空间头；仅 00:00–07:00 窗口或新授权执行）

- 预注册草案：`experiments/computer_use/m664_florence_finetune_align.py`：加载本地缓存 Florence-2-base remote-code（audit_env + timm_stub，正确权重）；解冻 DaViT vision_tower 90.4M（可加轻量相关性/空间头，总参数 <1e8 级）冻结 language_model；训练数据 = 合成 base 5000 对（可扩展 M658 生成）+ 训练域 387/521 样本（绝不 GIMP）；输入 392×248 或 196×124，在线水平翻转等变增强 p=0.5 + flip TTA；损失 MSE on d_norm；GPU 12GB；合成 holdout 与 GIMP seed60/61/62 离线评估（同 M659 指标）；验收 synth holdout ≤0.25 px 且 GIMP ≤0.15 px/≤1 键 ≥0.70；若未达停止预训练微调路线并记录边界；0 采集；不宣称 H' 已解。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-27 | v1.0 | M663：M662 学习型探测收口 + 预训练微调窗口计划 **663-ok**（报告 §6.3.35 + M486 §8 + GOAL v3.81 + changelog v3.108；只读；0 训练/0 采集） |
