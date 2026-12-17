# M240 预注册（blocking-instrument）：真实 QGIS 环境反馈策略**活跃单步延迟/成本标定**

> 日期：2026-12-17（今日训练预算 11.4/600 分钟；采集 1/2；本步 **0 采集 / 0 点击**；确定性 M220 配方 CPU 重训约 0.7 训练分钟；≤10 分钟）
> 标记：`blocking-instrument`（真实 GUI 成本证据）：终极目标要求成本低约两个数量级；目前只有 M4 合成 Tk 的 ~1/112，真实 QGIS 有 M223 同集 8B 延迟 2,557.5ms/行、M226 8B+candidate-list 83,953ms/行，但**没有本机环境反馈策略的 live 单步活跃延迟**测量。
> `moves:` M5 真实 GUI 成本标定：在 live QGIS 上测量 30 次策略活跃单步延迟（`qgis_observation` + dedupe 观测、menubar 过滤、候选标准化 + 54 维特征 + 7,745 参数 ranker 评分；不含固定等待/点击），与 M223 8B 2,557.5ms、M226 8B 83,953ms 对照。
> `expected_delta:` 得到 live 策略活跃单步中位/均值/p25/p75 ms、全池评分 ms、观测 ms，以及相对 8B screenshot-only 与 8B+candidate 的比值；如实报告是否达到 1/100；若未达，记录成本边界（不 cherry-pick、不换算口径）。
> `stop_rule:` 一次预注册测量（≤10 分钟）；0 采集；0 点击；确定性 M220 重训 ≤1 训练分钟；固定指令/协议，不调参；若观测/模型异常或超时记录 blocker；不重训 Florence。

## 1. 测量协议（固定）

- 先确定性重训 M220 7,745 参数 ranker（旧 `cand_manifest` 68 可召回 + fanout 175，4 变体=972，seed20261216；CPU ~40s，计训练预算）；
- 确认 QGIS 主窗干净（Esc/close_dialogs，无对话框）；指令固定 `Click the 'Project' menuitem`；
- 连续 30 次迭代，每次都重新执行完整 live 策略前向（不用缓存）：
  1. **观测**：`RC.qgis_observation()` + `cb.dedupe(affordances, [2560,1440])`（含 bridge structure/actions+widgets + UIA descendants，约 235 候选），计时 `obs_ms`；
  2. **step1（实际菜单步骤）**：按 M229/M231 菜单栏区域过滤（中心在屏幕内且 y<60），调用 `M20.score(model, mu, sd, idf, filtered, instr)`（候选标准化 + 54 维特征 + 模型前向 + 同函数内 lexical2 诊断），计时 `score_menubar_ms`；
  3. **全池评分诊断**：对未过滤 235 候选同样调用 `M20.score`，计时 `score_full_ms`；
  4. **活跃单步** = `obs_ms + score_menubar_ms`（实际 step1 策略；不含 pyautogui 固定等待/点击/环境关闭），记录 `active_step_ms`；
- 不点击鼠标、不开菜单/对话框；QGIS 状态不变；每次迭代间 sleep 0.05s 保持队列空闲；记录每行数据与汇总 median/p25/p75/mean；
- 对照基准固定引用：
  - M223 同集 Qwen3-VL-8B 4-bit screenshot-only：median **2,557.5 ms/行**（175 行总 560.2s）；
  - M226 同集 8B+candidate-list 教师：median **83,953 ms/行**（20 trials 总 1223.5s）；
  - 比值 = 对照 ms / 策略活跃单步 ms。

## 2. 判读（如实报告）

- 若比值 ≥100（1/100）→ 记录真实 GUI 成本格在对应对照下达标；
- 若 <100（尤其对 screenshot-only 8B 可能只数倍）→ 如实记录**未达 1/100** 的成本边界，并报告相对 8B+candidate 的比值；
- 只报实测，不混用 Tk M4 ~1/112 口径；不改变模型/不选子集。

## 3. 边界

- 只测策略活跃计算时间（观测+评分），不含固定等待/人类延迟/点击耗时；live QGIS 单应用；当前 235 候选；30 次迭代受系统负载影响但同机同会话。
- 0 采集/0 点击/0 新数据；未重训 Florence；不外推其他应用或硬件。
