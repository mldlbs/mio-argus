# M567 结果：M565/M566 收口后只读健康检查 **567-health-ok**——QGIS canonical ok、无残留应用进程、unpushed 0、预算一致、证据文件 **302/302**；0 训练/0 采集

> 日期：2026-12-24（今日训练 6.36/600 分钟；采集 4 cap null）　预注册：`M567_PREREG.md`（567-health-ok = qgis ok + leftovers 空 + unpushed 0 + budget ok + 文件齐全）
> 成本：**0 训练、0 采集**（只读健康检查；QGIS bridge 只读 canvas；audit_env python）。

## 1. 结果（`experiments/computer_use/m567_health_check.py` → `results/computer_use/m567_health_check.json`）

| 检查项 | 结果 |
|---|---|
| QGIS canonical（scale 318059.1985124024、extent 匹配、bridge ok） | **ok** |
| 残留应用进程（inkscape/scribus/blender/gimp/pcbnew/freecad/kicad） | **[] 无残留** |
| git 同步（origin/master..HEAD） | **unpushed 0** |
| 状态/预算一致（date 今日、train 6.36/600、collect_cap null） | **ok** |
| 关键证据文件 M454–M566（PREREG/RESULTS 循环 + 关键 JSON + 报告/GOAL） | **302/302 present** |
| issues | [] |
| 判定 | **567-health-ok** |

- 注：`git status --porcelain` 有 89–90 行既有未提交改动（AGENTS.md、docs/DUCK_EXEC_PROTOCOL.md、duck_* 脚本、LEDGER 等，非本次改动）；本步仅提交指定 M567 文件，不触碰既有改动。

## 2. 边界

- 只读健康检查；0 训练/0 采集/不启动应用。

## 3. 下一步（`M568`：Phase-2 Option B——尺度不变表示/动作重构，同一 129 样本协议下训练双帧策略预测归一化位移/目标中心，对比 M555 key-dose 输出；训练 ≤15 分钟，0 采集）

- 预注册草案：基于 M553/M555 同一 129 样本（Inkscape 44/Scribus 45/Blender 40，GIMP 留出 refs 0）与 `Phase1DualFrameNet`；**仅改输出表示**：目标从 key-dose（应用相关尺度）改为**归一化像素位移** `Δc_norm = (c_target − c_current)`（或目标对象中心 `c_target`，视当前/目标模板帧定义；在训练帧上用冻结 M550 检测器通用计算，无标签/无 oracle）；损失 L1；同 400 epochs、同超参；评估 GIMP 留出 20 任务：预测 Δc_norm 与真值 center diff（归一化宽度/像素）→ 用通用尺度换算（M565 稳健探测 px/key ~0.202，非 GIMP 调参）比较 key 误差/命中±1 键、审计口径（≤1 px）与 M555（exact 2/20、hit±1 5/20、MAE 6.95）；若仍弱则记录 A 数据规模为主瓶颈；0 采集；≤20 分钟（GPU 400ep ~5.3 分钟）；**判定 568-ok = 训练与 GIMP 留出评估完成并保存 JSON/MD**。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M567：M565/M566 收口后只读健康检查 **567-health-ok**（QGIS canonical ok、无残留、unpushed 0、预算一致、证据 302/302；0 训练/0 采集） |
