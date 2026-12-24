# M563 预注册（M562 结果收口——报告 §6.3.4 + M486 §8 Option C 边界/下一步；只读文档；0 训练/0 采集）

> 日期：2026-12-24（今日训练 6.36/600 分钟；采集 4、cap null；本步 **0 训练、0 采集**，只读文档更新；墙钟 ≤10 分钟）
> 背景：M562 GIMP 留出 live 通用视觉伺服 20/20 执行，冻结 tol=0.004 通用判据 success 20/20，但审计 XCF 真值误差中位 5.5 px（0–8 px）、严格≤1 px 仅 2/20、4 任务零动作判成功、tol 折算键当量跨应用不等（GIMP 7.4/Scribus 5.3/Inkscape 1.4/Blender 0.44）、1 键探测 px/key 噪声大（0.0085–0.4704 vs 真 ~0.211）——需诚实收口并更新 Option C 边界/下一步。
> `moves:` H' Phase-2 Option C 收口：报告 §6.3.4 + M486 §8 更新（M562 真实误差/尺度不等价/探测噪声边界与尺度不变判据计划）；只读文档。
> `expected_delta:` `M5_REAL_GUI_REPORT.md` §6.3.4（M562 表/审计真值误差分布/tol 键当量换算/探测噪声/结论：宽判据 20/20 非精确成功，严格≤1 px 仅 2/20）；`M486_CLAIM_GAP_ANALYSIS.md` §8 更新 Option C 结果与下一步（尺度不变成功判据 ≤0.5×probe px_per_key、稳健多键探测；不 GIMP 调参）；changelog v3.08；GOAL v2.80；`results/computer_use/M563_RESULTS.md`；**判定 563-ok = 文档更新且 check_status_numbers 通过**；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **563-ok**：报告 §6.3.4 + M486 §8 更新 + changelog v3.08 + GOAL v2.80 + M563_RESULTS + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档收口；0 训练/0 采集/0 推理。
