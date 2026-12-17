# M245 结果：3 个其他 checkable 动作可逆状态泛化 **6/6 = 100%（strong）**——checked 翻转/恢复全部成功

> 日期：2026-12-17　预注册：`M245_PREREG.md`（3 动作 ×2 trials=6；strong ≥5/6、partial 4/6、fail ≤3/6；恢复 6/6）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **32.7 秒**（计 0.5 训练分钟）；live 脚本 **1.23 分钟**；今日训练预算 **14.7/600 分钟**、采集 **1/2**。

---

## 1. 结果（UIA-only 候选池；bridge checked 双向验证；全部恢复基线）

| 动作（2 trials 各） | 基线 checked | 点击后 | 恢复 | 成功 | 关键观察 |
|---|---:|---:|---:|---:|---|
| **Show Map Tips** | True | **False** 5→ | **True** | **2/2** | top1 QToolButton/CheckBox rect `[1189,49,32,31]`；pd_after 0.046/0.0066；restore |pd| 0.041/0.0003，key diff 1/0→恢复 |
| **Show Unplaced Labels** | False | **True** | **False** | **2/2** | top1 QToolButton/CheckBox rect `[835,88,32,31]`；pd_after 0.0466/0.0075；restore |pd| 0.045/0.0013，key diff 1/0→恢复 |
| **Filter Browser** | False | **True** | **False** | **2/2** | top1 QToolButton/CheckBox rect `[54,146,24,23]`；pd_after 0.621/0.615；key diff 44→0（恢复）；restore |pd| 0.0063/0.0013 |

- 总计 **6/6 = 100%（strong）**：3/3 动作 top1 选择正确/enabled/clicked；checked **6/6 翻转**、二次点击 **6/6 恢复基线**；pixel/key 变化与恢复一致；bridge ping ok、无遗留对话框；结束时 4 个动作状态回到基线（Temporal False、Show Map Tips True、Show Unplaced Labels False、Filter Browser False）；
- 观测耗时 ~199–222ms（缓存 wrapper UIA-only），评分 ~7–9.6ms；0 采集。

## 2. 判定与边界

- 预注册判定 **strong（6/6）**；可逆 checked 状态控制从 M244 单动作（Temporal Controller 5/5）扩展到 3 个其他 enable checkable 工具栏动作（含基线 True/False），证明该状态验证与 UIA-only 观测路径可泛化；
- 边界：单 QGIS/4 个 checkable 动作/6 trials；只验证 checked 状态与像素/候选变化，不外推其他控件/软件；0 采集、未重训 Florence；确定性重训 0.5 训练分钟已计。

## 3. 下一步（`M246`：**4 步双 toggle 状态序列**组合）

- 在同一 episode 中交错切换/恢复两个 checkable 动作（4 次策略点击），每步后读 bridge checked 验证预期状态，最后恢复全部基线；3 个序列 ×2 trials =6 trials：
  1. `Show Map Tips`→False，`Filter Browser`→True，`Filter Browser`→False，`Show Map Tips`→True
  2. `Show Unplaced Labels`→True，`Temporal Controller`→True，`Temporal Controller`→False，`Show Unplaced Labels`→False
  3. `Filter Browser`→True，`Show Unplaced Labels`→True，`Filter Browser`→False，`Show Unplaced Labels`→False
- 判据：6 trials 完整 4 步状态序列（每步选择/点击/checked 验证+最终全部回基线）**≥5/6 = strong、4/6 = partial、≤3/6 = fail**；恢复必须 6/6；UIA-only 观测；0 采集、live ≤30 分钟、确定性 M220 重训 ~0.5 分钟；若 ≤3/6 或恢复失败记 blocker；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M245：3 其他 checkable 动作×2 trials=6/6 strong（Temporal 之外 Show Map Tips/Show Unplaced Labels/Filter Browser 全部 checked 翻转+恢复；pixel/key 一致；restore 6/6）；下一步 M246 4 步双 toggle 状态序列组合 |
