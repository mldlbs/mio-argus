# M660 预注册（传统 template match 视觉 + 在线系统辨识闭环基线——合成真实视觉噪声闭环 + GIMP live eval-only 20 任务对照 M565；0 训练/0 采集）

> 日期：2026-12-27（M659 网络验收失败后按用户修改计划转向简单方法：传统视觉 + 在线系统辨识；本步 M660 为修改后计划中的“在线系统辨识+联合闭环验证”基线，不训练网络/不做 RL/蒸馏；0 采集；GIMP 仅评估不调参）
> - 交付 1 `experiments/computer_use/m660_synth_closed_loop.py`（合成闭环、真实视觉噪声）：复用 M658 合成渲染与动力学（base 线性 vs holdout 非线性/边界/缩放/延迟/遮挡/形变）；每 episode（各 150）：
>   - 视觉测量用固定传统算法（不调参）：`template_match`（冻结 M550 bbox 从 target_template 取模板，`cv2.matchTemplate(TM_CCOEFF_NORMED)` 匹配 current；低分<0.15 回退 phase correlation）、`phase_correlation`、`M550 centroid`；
>   - 控制器：探测（固定 k=5，若 |Δ|<0.6 px 再探 5；或 LS 累积在线更新 g=ΣkΔ/Σk²），随后最多 3 轮闭环：keys=clamp(round(remaining_px/g), ±30)，应用真实动力学（含 holdout 机制），重新渲染 current 后用同一视觉算法测量中心，更新 LS 增益；成功判据：|true x_final − xt| ≤ 1.0×g_true（1 键尺度不变）；报 ≤1 键成功率、总键、轮数、视觉测距误差中位/max、增益误差；
>   - 目的：检验简单视觉+在线辨识在**真实视觉误差**下是否仍能工作，以及 holdout 机制下退化幅度；
> - 交付 2 `experiments/computer_use/m660_gimp_template_online_live.py`（GIMP 留出 live 20 任务，eval-only 不调参；协议类似 M565/M626）：
>   - fresh XCF seed60 20 任务（m551/m565 任务规格）；每任务：打开 GIMP → 初始截图；`target_template_png` 上冻结 M550 检测器取 bbox（失败用全图）；`template_match` 在初始截图定位当前对象中心 c_cur（低分<0.15 回退 phase correlation；再失败回退冻结 M550 质心）；c_tgt 由 target_template bbox 中心（模板匹配位置 = 当前对象位置，d = c_tgt_bbox − c_cur_match）；
>   - 通用探测：方向=sign(c_tgt−c_cur)，按 5 键 → Ctrl+S → 截图 → 同视觉测 c1；若 |c1−c0|×392 < 0.6 px 加按 5 键再测；LS 估计 g = Σ(k·Δpx)/Σ(k²)（有符号，同一方向）；
>   - 闭环最多 3 轮：remaining_px=(c_tgt−c_cur)×392；keys=clamp(round(remaining_px/g), ±30)；按键 → Ctrl+S → 截图 → 同视觉测 c_new；用本次 (keys, Δpx) 更新 LS 增益 g=ΣkΔ/Σk²（在线系统辨识）；若 |c_tgt−c_cur|≤1.0×g/392（1 键）或视觉不可判/已 3 轮则停止；结束时 `read_offsets` headless XCF 仅审计；
>   - 记录：success/20（≤1 键）、≤0.5 键、审计误差中位/max、≤1 px、每任务 keys/rounds/g_est/视觉误差、总键、seconds、remaining_pids、QGIS canonical；对照 M565 手工固定探测 live 18/20=0.90 与 five_12345 学习 0.617；
> - **判定 660-ok = 合成闭环三视觉×两辨识基线完成 + GIMP live 20 任务执行并保存 JSON/MD + check_status_numbers 通过**；0 训练/0 采集；GIMP eval-only 不调参；仅清理自有 GIMP pid；新 scratch `m660_live_xcf`/`m660_shots`；kill criteria：GIMP live 成功 <12/20 或严重错误 → 如实记录边界（但仍完成评估）；不宣称 H' 已解。

## 1. 判定（锁定）
- **660-ok**：合成闭环 + GIMP live 20 任务执行并写 JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法执行。

## 2. 边界
- 传统视觉 + 在线辨识基线（非学习、非 80M/RL/蒸馏）；GIMP 仅评估零训练/零调参；0 采集；不宣称 H' 已解。
