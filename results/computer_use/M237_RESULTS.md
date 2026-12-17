# M237 结果：**4 步顺序闭环 5/5 = 100%（strong）**（菜单 A→对话框→`取消`关闭→再开另一菜单 B）

> 日期：2026-12-17　预注册：`M237_PREREG.md`（5 安全序列；strong ≥4/5、partial 3/5、fail ≤2/5；恢复 100%）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **39.8 秒**（计 0.7 训练分钟）；live 脚本 **2.7 分钟**；今日训练预算 **7.8/600 分钟**、采集 **1/2**。

---

## 1. 结果（5 序列 × 4 步；本地化 `取消`；step4 不同菜单 B）

| 指标 | 结果 |
|---|---:|
| 完整 4 步闭环成功 | **5/5 = 100%（strong）** |
| Step1 菜单 A 选择 / 打开 | 5/5 / 5/5 |
| Step2 菜单项选择 / 对话框打开 | 5/5 / 5/5 |
| Step3 `取消` 选择 / 对话框 hwnd 关闭 | 5/5 / 5/5（无 fallback） |
| **Step4 菜单 B 选择 / 打开验证** | **5/5 / 5/5** |
| 恢复（bridge ping ok、无遗留） | **5/5** |

逐序列（全部 4 步成功）：
1. `Project→Properties…→取消→Settings`：Project Properties — CRS 关闭后成功打开 Settings 菜单
2. `Layer→Embed Layers and Groups…→取消→Project`：Select Layers and Groups to Embed 关闭后打开 Project 菜单
3. `Settings→Interface Customization…→取消→Raster`：Interface Customization 关闭后打开 Raster 菜单
4. `Settings→Options…→取消→Layer`：Options — User Defined CRS 关闭后打开 Layer 菜单
5. `Raster→Raster Calculator…→取消→Settings`：Raster Calculator 关闭后打开 Settings 菜单

- 所有 step3 对话框作用域候选均有 `取消`（enabled=True），点击后对话框 hwnd 消失；随后重新 `qgis_observation` 主窗候选池，menubar 区域过滤选择不同菜单 B 并验证下拉打开；5/5 restored、0 错误点击、0 fallback。

## 2. 判定与边界

- 预注册判定 **strong（5/5 = 100%）**；这是首次 **4 个顺序策略动作**（含动态候选池变化：主窗→下拉菜单→对话框→主窗→另一菜单）全部成功的 live 闭环；证明策略可在对话框取消/窗口关闭后恢复主窗状态并继续多步选择；
- 累计本日真实 QGIS 环境反馈闭环：单步 live 10/10（M220）→ 两步 14/14 strong（M229/M231）→ 三步本地化 14/15 strong（M234/M235/M236）→ 四步 5/5 strong（M237）；仍为 QGIS 单应用、精确可访问名 + 本地化按钮模板；0 采集、未重训 Florence；hard NL 语义 blockers（M225-M228）仍记录；
- 小策略确定性 M220 配方重训 39.8s 已计 0.7 训练分钟；live 标签未入训练。

## 3. 下一步（`M238`）

- **6 步组合闭环（两个对话框依次打开并取消）**：同一 episode 内 step1 菜单 A → step2 菜单项打开对话框 A → step3 `取消`关闭 → step4 菜单 B → step5 菜单项打开对话框 B → step6 `取消`关闭 → 恢复；5 个安全序列：
  1. Project→Properties… + Settings→Keyboard Shortcuts…
  2. Layer→Embed Layers and Groups… + Raster→Align Rasters…
  3. Settings→Interface Customization… + Mesh→Mesh Calculator…
  4. Settings→Options… + Layer→Embed Layers and Groups…
  5. Raster→Raster Calculator… + Settings→Interface Customization…
- 判据：5 个序列完整 6 步闭环 **≥4/5 = strong、3/5 = partial、≤2/5 = fail**；恢复必须 100%；记录每步验证、dialog hwnd/取消候选、所有窗口标题；0 采集、live ≤30 分钟、确定性 M220 重训 ~0.7 分钟；若 ≤1/5 或恢复失败记 blocker；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M237：4 步顺序闭环 5/5=100% strong（菜单/对话框/取消 5/5，恢复后 step4 另一菜单打开 5/5，恢复 5/5，0 fallback）；下一步 M238 6 步双对话框顺序闭环 |
