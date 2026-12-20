# M384 预注册（Sprint 3B Near-Target 覆盖修复：现有真实截图上扩展目标标量 + 覆盖率/标签/隔离/图像不变审计；0 训练/0 采集）

> 日期：2026-12-20（按用户修正后的 Sprint 3 顺序：3B 覆盖修复 → 3C 单/双头消融 → 3D 动作后截图 → 3E live；本步仅 3B，**0 训练、0 采集**）
> 背景：M383 审计发现目标配对仅 ±{8,16,24,32,48}（加 orig），所有数据集 **zero-dose 与 |dose|≤1 样本为 0**，饱和 |15| 占 37.7%，双头一致率仅 ~22%。用户指示：不重采/不合成截图，直接在现有真实截图上扩展目标标量，补全 near-target 控制域，并先把监督目标定义修正再决定双头去留。
> `moves:` M5-V 训练数据引擎 Sprint 3B：在真实截图上扩展目标配对覆盖 near-target（Δx∈{−6,−4,−2,0,2,4,6}），使 zero/±1/±2/±3 剂量均有监督样本；不合成图像、不重采。
> `expected_delta:` 对 M375 v4（27 tasks/38 独立截图）与 M374 v3 全屏有效（17 tasks/28 截图）真实步骤：保留原配对 orig + x_before±{8,16,24,32,48}，新增 near-target Δx∈{−6,−4,−2,0,2,4,6}（target∈[6,214]；越界跳过并计数）；所有剂量标签严格按现有 Oracle 公式 `dose=clamp(round((target_x−x_before)/2),−15,15)` 计算（不用距离区间替代舍入）；产出 `results/computer_use/m384_near_target_expansion.json` + `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/near_target_pairs_m384.json`：
> 1. **独立性统计**：独立截图数 vs 配对数分别报告（v4 38 张→扩展后配对数；每截图目标覆盖 min/median/max）；
> 2. **near-target 覆盖**：v4 与 v3 全屏的 dose 直方图、zero / +1 / −1 / +2 / −2 / +3 / −3 各自计数（要求均 >0）、near-target（|Δx|≤6）样本数、距离区间分桶（|Δx|: 0, 2, 4, 6, 8–16, 18–32, 34–48）样本与剂量分布；
> 3. **边界/舍入探针**：独立记录奇 Δx∈{−7,−5,−3,−1,1,3,5,7} 的公式舍入结果（round-half-to-even）供检查（不加入训练样本，保持与 live 偶 Δx 协议一致）；
> 4. **标签一致性 Oracle**：所有配对样本按公式重算 vs 标签 0 不匹配；原步骤记录动作 vs 公式不匹配 0；越界跳过计数；
> 5. **质量门禁**：原始图片不变（v4 38 张 PNG 存在、392×248、sha256 独立数=38、无新增 PNG=0 合成图像）、task 隔离（v4 train/val 对重叠 0；v3 全屏 vs v4 留出 0）、重复目标去重、图像完整性损坏 0；
> **3b-ok = v4 near-target 剂量 zero/±1/±2/±3 计数均 >0 且 oracle 不匹配=0 且图像不变/合成=0 且 task 隔离通过；否则 3b-fail**；0 训练/0 采集；保存 `M384_RESULTS.md`。
> `stop_rule:` 一次离线审计/扩展 ≤10 分钟；0 训练、0 采集；不修改任何现有 PNG/manifest（只新增扩展配对 JSON）；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **3b-ok**：v4 near-target 剂量 {0,+1,−1,+2,−2,+3,−3} 每类计数 >0 且 oracle 标签不匹配=0 且 原始图片不变（无新增 PNG/无修改）且 task 隔离重叠=0 且 图像损坏=0；
- **3b-fail**：任一不满足。

## 2. 边界
- 仅目标标量扩展（现有真实截图不变，无合成图像）；0 训练/0 采集；模型对比（双头 vs 单头、near_target_exact、no_op_precision、逐截图/task/距离分桶）留待 M385（3C）。
