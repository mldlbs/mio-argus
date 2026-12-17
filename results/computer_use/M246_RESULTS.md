# M246 结果：4 步双 toggle 状态序列 **5/6 = 83.3%（strong）**；5 个序列全 4 步通过，1 次单击未翻转但已恢复

> 日期：2026-12-17　预注册：`M246_PREREG.md`（3 序列 ×2 trials=6；strong ≥5/6、partial 4/6、fail ≤3/6；恢复 6/6）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **46.0 秒**（计 0.8 训练分钟）；live 脚本 **1.77 分钟**；今日训练预算 **15.5/600 分钟**、采集 **1/2**。

---

## 1. 结果（UIA-only；每步 bridge checked 验证）

| 序列（各 2 trials） | 成功 | 说明 |
|---|---:|---|
| seq1: `Show Map Tips`→False, `Filter Browser`→True, `Filter Browser`→False, `Show Map Tips`→True | **2/2** | 4 步全部正确翻转，最终基线恢复 |
| seq2: `Show Unplaced Labels`→True, `Temporal Controller`→True, `Temporal Controller`→False, `Show Unplaced Labels`→False | **2/2** | Temporal 面板状态像素差 ~7.50 翻转/恢复，最终基线 |
| seq3: `Filter Browser`→True, `Show Unplaced Labels`→True, `Filter Browser`→False, `Show Unplaced Labels`→False | **1/2** | trial1 全 4 步成功；trial6 第1步 Filter Browser 点击后 checked 仍 False（期望 True；pd 0.1654）、step fail 后中止该序列，最终基线已保持/恢复 |
| **合计** | **5/6 = 83.3%（strong）** | 恢复 6/6；0 错误点击；0 recovery/fallback |

- 5 个完整成功 trial 各 4 步：每步 top1 正确、enabled/clicked、checked 翻转符合预期、`step_ok=True`；最终所有涉及动作 checked 回到基线；像素/候选最终基本恢复（pd_final 0.0016–0.2839，keysdiff_final 0/1 等动态差异）。
- trial6 失败：`Filter Browser` top1 正确（QToolButton/CheckBox `[54,146,24,23]`）且 clicked=True，但 1.0s 后 checked 仍 False；序列立即中止，未误改其他状态；baseline 保持 False、restored=True；按预注册主判据 5/6=strong（不是恢复失败）。
- 观测/评分：每步 UIA 观测约 200ms 级、评分 ~7–10ms；0 采集、未重训 Florence；结束后状态：Temporal Controller False、Show Map Tips True、Show Unplaced Labels False、Filter Browser False（均基线）。

## 2. 判定与边界

- 预注册判定 **strong（5/6）**：单 episode 4 步交错两个 checkable 动作的状态追踪在 5/6 成功，证明 M244/M245 的 checked 状态验证/恢复在序列组合下可用；1 次单击未翻转（可能点击时序/焦点）并未造成不可恢复；
- 边界：4 个 checkable 动作/6 trials/单 QGIS；UIA-only；0 采集；未重训 Florence；不外推其他动作或跨软件。

## 3. 下一步（`M247`：跨应用环境反馈试点——Notepad 菜单）

- 检验同一 UIA-only 7,745 参数环境反馈策略在**另一应用 Notepad** 的可访问菜单名上是否工作（策略从未在 Notepad 上训练/调参）：
  - 启动 Notepad（空白文档，无输入；结束时关闭不保存/不写任何文件）；缓存 Notepad 主窗 UIA wrapper；
  - 4 个安全任务：`Click the 'File' menuitem`、`Click the 'Edit' menuitem`、`Click the 'View' menuitem`、`Click the 'Help' menuitem`（仅打开菜单后 Esc，不选菜单项）；每步 UIA-only 候选池评分 top1、安全白名单仅目标菜单名、点击后验证菜单打开（UIA 可见 MenuItem 数增加 / 截图变化），Esc 关闭并验证恢复；
- 预注册判据：4 任务菜单打开+恢复 ≥3/4 = strong、2/4 = partial、≤1/4 = fail/blocker；记录 top1/rect/class、菜单打开验证、恢复；0 采集、live ≤30 分钟、确定性 M220 重训 ~0.6–0.8 分钟；若 ≤1/4 记跨应用 blocker（不重训 Florence）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M246：4 步双 toggle 序列 5/6=83.3% strong（seq1 2/2、seq2 2/2、seq3 1/2；trial6 Filter Browser 点击后 checked 未翻转但已恢复基线）；restore 6/6；0.8 train min，0 collection；下一步 M247 跨应用 Notepad 菜单环境反馈试点 |
