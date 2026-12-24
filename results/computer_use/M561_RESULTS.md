# M561 结果：H' Phase-2 选项 C 通用视觉反馈控制器离线可行性 **561-ok**——冻结 M550 检测器可判率 100%（80/80 任务），模拟单键探测 px/key：Scribus 0.296 / Inkscape 1.096 / Blender 3.537 / GIMP 0.211；模拟 dose exact：Scribus 0.95、Inkscape/Blender/**GIMP 留出 1.00**（MAE 0/0/0/0.1）；单轮±15 clamp 下 sim_success 0.80–1.00（未过项均为需 >15 键、live 多轮可继续）；写出 live 协议/kill criteria；0 训练/0 采集/0 推理/不启动应用

> 日期：2026-12-24（今日训练 6.36/600 分钟；采集 4 cap null）　预注册：`M561_PREREG.md`（561-ok = 可行统计与 live 协议写入且 check_status_numbers 通过）
> 成本：**0 训练、0 采集、0 推理**（只读 PNG/JSON 统计；audit_env python）。

---

## 1. 离线可行性结果（`experiments/computer_use/m561_generic_visual_servoing_feasibility.py`；冻结 M550 检测器忽略贴边饱和连通块 + 离线模拟“单键探测”：用 pre→首个 post 帧对 + 审计 dose 反算 px/key 仅作离线模拟；GIMP 留出仅冻结评估未调参）

| 应用 | n | 可判率 | 模拟 px/key 中位 | 模拟 dose exact | hit±1 | MAE（键） | 单轮 sim_success(tol=0.004) | sim final err 中位 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Scribus v1 | 20 | 100% | 0.296 | 0.95 | 0.95 | 0.10 | 0.85 | 0.0001 |
| Inkscape v7 | 20 | 100% | 1.096 | 1.00 | 1.00 | 0.00 | 0.80 | 0.0000 |
| Blender v1 | 20 | 100% | 3.537 | 1.00 | 1.00 | 0.00 | 1.00 | 0.0000 |
| **GIMP v1（留出，仅评估）** | 20 | **100%** | **0.211** | **1.00** | **1.00** | **0.00** | **0.85** | **0.0000** |

- 单轮 sim_success 未过的 10 项（Scribus 3、Inkscape 4、GIMP 3）全部是所需键数 >15（est/true 均被 ±15 clamp；GIMP task9/12/20 final err 0.0044–0.0049 略 >tol）——live 闭环按多轮（每轮 ≤15 键后重测中心）可继续到目标；不是检测/px-per-key 预测错误（dose exact 均 1.0，px 位移估计准确）。
- **GIMP 留出冻结模拟 dose exact 20/20（1.00）、MAE 0.00**：纯通用像素检测 + 通用截图差测得的 px/key（0.211 px/键）+ 视觉伺服算术，**无训练、无每应用 headless oracle 反馈、无 GIMP 调参**——在 Task A 离线单步意义上可解；注：这属手工视觉伺服算法（非 10⁷–10⁸ 学习策略，不满足 H' 的形式条件），但给出强对照：**任务/反馈本身在通用像素与通用差分下是可做的**，M553–M555 学习策略留出弱是学习/数据规模问题而非任务不可判。
- 判定 **561-ok**：可行性统计 + live 协议/kill criteria 写入 `results/computer_use/m561_generic_visual_servoing_feasibility.json` + `M561_RESULTS.md`；`check_status_numbers` 通过。

## 2. Live 协议草案（M562 用，0 训练/0 采集）

- 对象：GIMP 留出 20 任务（seed60 XCF 已存在），每任务打开 XCF（复用 m551 setup：对话框/窗口/focus/red 检测；selection verify 可用一次 arrow 校验，但**反馈环只用截图**）。
- 反馈环：①截当前 392×248 截图与 target_template 图；②冻结 M550 检测器得 `c_cur, c_tgt`；③若 `|c_cur-c_tgt| <= 0.004` 成功；④方向 `sign(c_tgt-c_cur)`，按 1 键探测 → 截图 → 检测 `c_after` → `px_per_key = |c_after-c_cur|*392`（若 0/异常重试 1 次）；⑤剩余 `remaining_keys = clamp(round((c_tgt-c_after)*392/px_per_key), -15, 15)` → 按方向键 `remaining_keys` 次 → Ctrl+S 等待 → 截图重测；⑥最多 8 轮或直到 `|c_cur-c_tgt|<=tol`；成功判定=通用检测器中心匹配 tol=0.004（**不使用 headless XCF read 作反馈**；只在结束用 read_offsets 审计对照）。
- **Kill criteria**：GIMP 留出 live 成功 <10/20（<50%）或检测不可判 >20% → 记录通用视觉反馈控制器边界，不在 GIMP 调参；若成功 ≥10/20 记录实际成功率/轮数/耗时/px/key。
- 预算：20 任务 ×~10–20s ≈5–8 分钟；0 训练/0 采集；仅清理自有 GIMP pid、QGIS canonical 恢复/核验。

## 3. 边界

- 离线模拟用审计 dose 反算 px/key（live 用一键探测无需标签）；单模板 Task A、当前高饱和对象/受限截图外观；GIMP 留出冻结评估未调参；手工视觉伺服非学习策略；0 训练/0 采集/不启动应用；不宣称 H' 或任意界面已解。

## 4. 下一步（`M562`：GIMP 留出 20 任务 live 通用视觉伺服评估——1 次 live 评测；0 训练/0 采集）

- 预注册草案：实现 `m562_gimp_generic_visual_servoing_live.py`：按上述 live 协议（冻结 M550 检测器 + 1 键探测 + 多轮视觉伺服 + 通用检测器成功判定；反馈环不使用 headless XCF read；仅审计）；20 任务；记录 success/20、轮数、按键数、px/key、耗时、残留 pid、QGIS canonical；**判定 562-live-ok = 20 任务全部执行并保存 JSON（成功/失败如实记录）**；随后 M563 收口与对照（vs M555 小策略、M557 VLM）。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M561：H' Phase-2 选项 C 通用视觉反馈控制器离线可行性 **561-ok**（冻结 M550 检测器 100% 可判；模拟 px/key Scribus 0.296/Inkscape 1.096/Blender 3.537/GIMP 0.211；dose exact 0.95/1.0/1.0/GIMP 留出 1.0；sim_success 0.80–1.00（未过项均 >15 键需多轮）；live 协议/kill criteria 写入；0 训练/0 采集/0 推理/不启动应用） |
