# M244 结果：真正可逆 checkable toggle `Temporal Controller` **5/5 = 100%（strong）**——checked False→True→False、像素/候选恢复

> 日期：2026-12-17　预注册：`M244_PREREG.md`（5 trials；strong ≥4/5、partial 3/5、fail ≤2/5；恢复必须 5/5）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **32.1 秒**（计 0.5 训练分钟）；live 脚本 **1.42 分钟**；今日训练预算 **14.2/600 分钟**、采集 **1/2**。

---

## 1. 结果（UIA-only 候选池含 CheckBox/ToolButton；实际按钮 rect `[689,49,32,31]` QToolButton/CheckBox）

| 指标 | 结果 |
|---|---:|
| 完整 toggle+restore 成功 | **5/5 = 100%（strong）** |
| top1 选择正确 / safe / clicked | 5/5 / 5/5 / 5/5 |
| bridge `checked`：基线→点击后 | **False→True 5/5**（状态改变 5/5） |
| 第二次点击恢复 | **checked 回 False 5/5** |
| 像素恢复（vs 基线） | 5/5（pd_restore 0.0009–0.0012–0.0043 ≤0.005；状态变化 pd_after ≈7.495–7.498） |
| 恢复 | **5/5**；ping ok；无遗留对话框 |

- 逐 trial（全成功、无 fallback）：top1 均为 `Temporal Controller`（QToolButton/CheckBox rect `[689,49,32,31]`，enabled=True）；第一次点击后 bridge checked=False→True、全屏像素差 ~7.496、候选 key symdiff=4；第二次点击后 checked=True→False、restore pixel diff ~0.001、候选 key symdiff=0；观测中位 ~211ms（优化 UIA 缓存 wrapper），评分 ~7.4–9.5ms。
- 观测修正（M243 教训）：bridge action `rect [1164,53]` 与真实屏幕 UIA CheckBox rect `[689,49]` 不一致；M244 采用 UIA-only 候选池（含 CheckBox/ToolButton），bridge structure 只用于验证 `checked` 状态；因此点击真实按钮成功且无坐标错误。
- 预注册判定 **strong（5/5 = 100%）**；状态改变和恢复均被环境反馈（bridge checked + 像素/候选）双向确认；QGIS 状态回到基线 checked=False、无遗留对话框、0 采集。

## 2. 判定与边界

- **成立**：首次成功完成可逆真实状态改变任务（不只是打开/取消）：`Temporal Controller` checked False→True→False 5/5；验证 M243 的失败根因（非 checkable 动作/坐标重复）已正确绕过；
- 边界：单 QGIS/单 checkable 动作 5 trials；UIA-only 候选池；Temporal Controller 面板视觉状态变化大（pd≈7.5）但恢复精确；0 采集、未重训 Florence；未重训；不外推其他动作。

## 3. 下一步（`M245`：其他 checkable 动作泛化）

- 用同协议（UIA-only 候选池 + bridge `checked` 验证 + 再点恢复）测试 **3 个其他 enabled checkable 动作 ×2 trials = 6 trials**（覆盖基线 True/False）：
  1. `Show Map Tips`（当前 checked=True；点击翻 False 再回 True）
  2. `Show Unplaced Labels`（checked=False；翻 True 再回 False）
  3. `Filter Browser`（checked=False；翻 True 再回 False）
  （均为 bridge 实测 checkable=True、enabled=True；若某动作无 UIA 候选/选中失败按实记录 fail，不换任务）
- 判据：6 trials 完整 toggle+restore **≥5/6 = strong、4/6 = partial、≤3/6 = fail**；恢复必须 6/6；0 采集、live ≤30 分钟、确定性 M220 重训 ~0.5 训练分钟；若 ≤3/6 或恢复失败记 blocker；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M244：Temporal Controller 可逆 checkable toggle 5/5=100% strong（checked False→True→False 5/5，像素差 after≈7.496 / restore≈0.001，候选 diff 4→0，restore 5/5）；UIA-only 候选池修正坐标；下一步 M245 三个 checkable 动作泛化 |
