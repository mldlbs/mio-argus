# M660 结果：传统 template match 视觉 + 在线 LS 系统辨识闭环 **660-ok（GIMP live 19/20=0.95，超过 M565 18/20 与 five_12345 0.617；非学习基线）**——合成真实视觉噪声闭环 base 47–51%、holdout 34–44%；GIMP 19/20、≤0.5 键 19/20、审计中位 1 px/max 7、≤1 px 18/20、总键 304、484.8s；1 任务失败 task14（视觉离群 d=147 + `red_not_detected` action error）；无残留/QGIS ok；0 训练/0 采集

> 日期：2026-12-27（M659 网络验收失败后按用户修改计划转向简单方法；本步 GIMP live eval-only，不训练/不调参/不采集）　预注册：`M660_PREREG.md`（660-ok = 合成闭环 + GIMP live 20 任务执行并保存 JSON/MD + check_status_numbers）
> 成本：**0 训练、0 采集**；合成闭环 38.0s CPU（`m660_synth_closed_loop.py`）；GIMP live 484.8s = 8.08 分钟（`m660_gimp_template_online_live.py`）；scratch `m660_live_xcf`/`m660_shots`。

## 1. Part A：合成闭环（真实传统视觉测量，150 episodes/config；`results/computer_use/m660_synth_closed_loop.json`）

| 配置（base / holdout） | 视觉算法 | 固定探测成功率 | LS 在线成功率 | LS / fixed 增益误差中位 |
|---|---|---:|---:|---:|
| base | template_match | 0.473 | **0.493** | 0.047 / 0.197 |
| base | phase_correlation | 0.253 | 0.293 | 0.818 / 0.909 |
| base | centroid_M550 | 0.473 | **0.507** | 0.045 / 0.133 |
| holdout | template_match | 0.347 | 0.387 | 0.269 / 0.193 |
| holdout | phase_correlation | 0.213 | 0.187 | 0.848 / 0.722 |
| holdout | centroid_M550 | **0.440** | 0.400 | 0.201 / 0.122 |

- 说明：合成合成图 1 键容差=px_per_key 0.1–0.6 px（比 GIMP 0.2px 更严），真实视觉测量误差（模板 2px/质心 3px）+ 遮挡干扰+holdout 机制导致闭环成功率仅 0.19–0.51；LS 把 base 增益误差中位从 ~0.19 降到 ~0.05，但成功率改善有限（+0.02–0.03）；holdout 非线性/延迟使 LS 未必更好。合成闭环暴露了传统视觉误差对 1 键阈值的支配性——这解释了为何 GIMP live 上高精度 template match（匹配分 0.97–0.999）很关键。

## 2. Part B：GIMP live（eval-only；template_match 视觉 + k=5/10 探测 + 最多 3 轮 LS 在线辨识闭环；`results/computer_use/m660_gimp_template_online_live.json`）

| 指标 | **M660 live 传统视觉+LS** | M565 手工（固定探测+M550） | five_12345 学习两轮 live |
|---|---:|---:|---:|
| 执行 / n | 20 / 20 | 20 / 20 | 60（三套规格） |
| 尺度不变 ≤1 键成功 | **19/20 = 0.95** | 18/20 = 0.90 | 37/60 = 0.617 |
| ≤0.5 键成功 | **19/20 = 0.95** | 17/20 = 0.85 | 30/60 = 0.50 |
| 审计 XCF 误差 | 中位 **1.0 / max 7.0 px**；≤1 px 18/20 | 中位/max 1/1 px；≤1 px 20/20 | 中位 1 / max 2–3 px |
| 总按键 / 耗时 | 304 / 484.8s | 308 / 542.2s | 862 / 1389.5s（三套） |
| 环境 | remaining_pids []、QGIS canonical ok | 无残留/QGIS ok | 无残留/QGIS ok |

- 逐任务：19 个成功任务视觉 d_final=0（≤0.5 键全部通过，审计误差 0–2 px）；task14 是唯一失败：探测正常（d0 −3 px、g 初始 0.2），第 1 轮 **视觉测量离群 d_after=147 px**（截图/匹配异常）使 g 估计跳至 11.96，第 2 轮按键触发 `red_not_detected` 动作错误，审计误差 7 px；属视觉异常+动作检测失败，不是控制律本身误差。
- 关键观察：template_match 匹配分 0.97–0.999（远高于 M658 传统脚本的 0.15 回退阈值），在 GIMP 高饱和对象上定位稳定精确；k=5 探测即得 g≈0.200–0.277 px/键（与 M565 px_per_key 范围 0.198–0.261 一致），LS 在线更新在 1–2 轮内把视觉残差压到 0；无需学习模型。
- **诚实结论**：
  1. **简单传统视觉（template match）+ 在线系统辨识闭环在 GIMP live 19/20=0.95**，超过 M565 手工 18/20=0.90（+1 任务）与学习 five_12345 0.617（+20/60 任务）；说明该任务上“传统视觉定位 + 探测增益辨识 + 闭环”已足够强，10⁸ 学习模型并非必要（对用户修改后架构与 C1 的启发）；
  2. 仅单任务失败且原因为视觉离群/动作检测错误；审计 max 7 px（该任务），其余 18/20 ≤1 px；中位总键 304 与 M565 308 持平、耗时略短（484.8s vs 542.2s）；
  3. 这不是学习策略，不改变当前学习策略最佳 five_12345 live 37/60=0.617 的证据；但它是传统非学习上界新基线（19/20=0.95），按用户计划 M661 需验证“不使用手工规则的学习型联合闭环”是否还能超过 M565（且现在门槛提高到 19/20）；0 训练/0 采集；GIMP 留出零训练/零调参；不宣称 H' 已解。

## 2. 下一步（`M661`：M660 收口 + 消融/联合闭环决策——只读文档/离线分析；0 训练/0 采集）

- 预注册草案：只读更新 `M5_REAL_GUI_REPORT.md` §6.3.34（M660 合成闭环 + GIMP live 表 + template match 强视觉观察 + task14 失败机制 + 对学习路线的启示：视觉定位是可分离子问题，学习模型应聚焦“探测策略/机制自适应”或与 template match 特征结合，而不是端到端回归）+ `M486_CLAIM_GAP_ANALYSIS.md` §8（传统 non-learned 新上界 19/20=0.95；M565 0.90；learned five_12345 0.617；下一步 M662 预注册“学习型增益/探测策略 + 传统 template match 视觉”的联合闭环：只学习探测动作/机制分类器（小型、合成+训练域），冻结 template match 测量，GIMP live 20 任务检验能否 ≥19/20 或在 holdout 机制模拟中超过固定/LS 基线；仍 0 采集，不再训练端到端大网络）+ changelog v3.105；GOAL v3.78；`M661_RESULTS.md`；判定 661-ok = 文档更新 + check_status_numbers 通过；0 训练/0 采集。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-27 | v1.0 | M660：传统 template match + 在线 LS 系统辨识闭环 **660-ok**（合成闭环 base 47.3–50.7%/holdout 34.7–44.0%；GIMP live **19/20=0.95**、≤0.5 键 19/20、审计中位 1/max 7 px、≤1 px 18/20、总键 304、484.8s；超过 M565 18/20 与 five_12345 0.617；task14 视觉离群+red_not_detected；无残留/QGIS ok；0 训练/0 采集） |
