# M593 结果：M592 收口 + 路线 B 关闭 / H' Phase-2 负边界最终总结 **593-ok**——报告 §6.3.14 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-25（今日训练 7 次/85.36 分钟 cap 600；采集 9 cap null）　预注册：`M593_PREREG.md`（593-ok = 文档更新且 check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.14：M592 诊断结果（2 任务 0/2 valid 全部 selection_failed；中央裁剪后仍检出超大饱和区域 419,382/24,812 px，点击中心不匹配 cube；仅 2 target_template PNG；189.5s；无残留/QGIS ok；按预注册关闭 Blender 路线 B）；路线 B 最终状态（Inkscape 49 + Scribus 44 可用、Blender 0；M585 单应用试点已负；路线 B 关闭）；H' Phase-2 综合总表（M555/M568/M571/M574/M576/M578/M580/M585/M557/M565）；结论：当前离线条件下 H' 学习策略不被支持（最佳学习 M574 1.015 px/4.766 键/≤1 键 0.20/clamp MAE 3.55 vs 手工通用 M565 18/20 非学习；本地 8B VLM 1/20；10¹⁰ 未测）；未来条件（联网预训练骨干/放宽 >10⁸ 边界、新任务族/真实外观多样性、更强架构+正则稳定训练，需新预注册/预算/授权）；GIMP 留出零训练/零调参；13.7M–34.1M 非 10⁸/10¹⁰。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M592–M593 Blender 失败/路线 B 关闭/H' 负边界/未来条件。
- `GOAL_MILESTONES.md` v3.11；报告 changelog v3.38；判定 **593-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M594`：Phase-2 关闭后维护模式只读健康检查与收口核验——health check + nightly_audit/check_status_numbers/check_deliverable；0 训练/0 采集）

- 预注册草案：只读健康检查（QGIS canonical、无残留应用进程、unpushed 0、预算/状态一致、关键证据文件 M454–M593）；并运行 `experiments/paper/nightly_audit.py`、`check_status_numbers.py`、`check_deliverable.py` 维护三件套（只读/不训练/不采集）；输出 `results/computer_use/m594_health_check.json` + `M594_RESULTS.md`；判定 594-health-ok = health ok + check_status_numbers 通过；随后保持维护模式（无新预注册路线不启动训练/采集），等待新路线授权（预训练骨干下载/新任务族）。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M593：M592 收口 + 路线 B 关闭 + H' Phase-2 负边界最终总结 **593-ok**（报告 §6.3.14 + M486 §8 + GOAL v3.11 + changelog v3.38；只读；0 训练/0 采集） |
