# M239 结果：6 步双对话框组合 **新 6 组合（含文件对话框）6/6 = 100%（strong）**

> 日期：2026-12-17　预注册：`M239_PREREG.md`（6 新安全序列；strong ≥5/6、partial 4/6、fail ≤3/6；恢复 100%）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训两次（首次运行在任务3 因文件对话框瞬态 helper 窗口选择错误崩溃 35.6s；修正后干净运行 40.0s；合计 1.3 训练分钟）；最终 live 脚本 **4.0 分钟**；今日训练预算 **11.4/600 分钟**、采集 **1/2**。

---

## 1. 结果（6 个新序列 × 6 步；文件对话框 Open/Save As/Add Layer Definition File 均 `取消` 关闭）

| 指标（6 序列） | 结果 |
|---|---:|
| 完整 6 步闭环成功 | **6/6 = 100%（strong）** |
| Step1 菜单 A 选择 / 打开 | 6/6 / 6/6 |
| Step2 菜单项 A 选择 / 对话框 A 打开 | 6/6 / 6/6 |
| Step3 `取消` 选择 / 对话框 A 关闭 | 6/6 / 6/6（0 fallback） |
| Step4 菜单 B 选择 / 打开 | 6/6 / 6/6 |
| Step5 菜单项 B 选择 / 对话框 B 打开 | 6/6 / 6/6 |
| Step6 `取消` 选择 / 对话框 B 关闭 | 6/6 / 6/6（0 fallback） |
| 恢复（bridge ping ok、无遗留） | **6/6** |

逐序列（全部成功）：
1. `Project→Open…`（Open Project 文件对话框）→`取消` → `Layer→Embed Layers and Groups…` → `取消`
2. `Project→Save As…`（Save Project As 文件对话框）→`取消` → `Mesh→Mesh Calculator…` → `取消`
3. `Layer→Add from Layer Definition File…`（文件对话框）→`取消` → `Raster→Raster Calculator…` → `取消`
4. `Settings→Interface Customization…` →`取消` → `Project→Open…` → `取消`
5. `Mesh→Mesh Calculator…` →`取消` → `Settings→Options…` → `取消`
6. `Layer→Embed Layers and Groups…` →`取消` → `Project→Save As…` → `取消`

- 所有对话框作用域候选有 `取消`（enabled=True），点击后 hwnd 消失；文件对话框未载入/未保存任何文件；6/6 restored、0 错误点击、0 fallback。
- 调试说明：首次运行在任务3（Add from Layer Definition File…）遇到 Qt 文件对话框两个新顶层窗口（空标题 helper + 实际对话框），脚本取到错误 hwnd 使作用域候选空而崩溃（`close_dialogs` 已清理）；修正为选面积最大的新窗口作为主对话框，并把 step3/6 作用域设为所有新窗口 hwnd、空候选时安全 fallback；第二次干净运行 6/6 strong。两次 CPU 重训合计 1.3 分钟已计预算。

## 2. 判定与边界

- 预注册判定 **strong（6/6 = 100%）**；六步双对话框组合在 M238 5/5 与 M239 6/6 共 **11/11 序列 strong**，覆盖文件对话框、设置/属性/计算器对话框、Embed Layers 等，说明多步环境反馈组合可在不同菜单/对话框类型上泛化；
- 仍为 QGIS 单应用、精确可访问名+本地化按钮模板（菜单英文/标准按钮中文）；0 采集、未重训 Florence；hard NL 语义 blockers（M225-M228）仍记录；live 标签未进入训练。

## 3. 下一步（`M240`：真实 GUI 策略延迟/成本标定，blocking-instrument）

- 目标：补齐真实 GUI 的**成本**证据（终极目标要求成本低两个数量级；目前只有 M4 合成 Tk 的 ~1/112，真实 QGIS 只有准确率/8B 延迟，未有本机策略单步延迟）。
- 预注册 `M240`：在 live QGIS 上测量 30 次策略活跃延迟（不含固定等待）：每次 `qgis_observation+dedupe` 候选观测时间 + 54 维特征/7,745 参数 ranker 评分时间；对比 M223 同集 8B screenshot-only 中位 **2,557.5 ms/行** 与 M226 8B+candidate-list 中位 **83,953 ms/行**；报告中位/均值/分位与比值；0 采集、0 点击、确定性 M220 重训 ~0.6-0.8 分钟；若真实策略延迟比值未能达 1/100，如实记录成本边界（不 cherry-pick）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M239：6 新组合 6 步双对话框闭环 6/6=100% strong（含 3 个文件对话框；每步 6/6、恢复 6/6、0 fallback）；文件对话框瞬态 helper hwnd bug 修正后重跑；共 2 次重训 1.3 训练分钟；下一歩 M240 真实 GUI 策略延迟/成本标定 |
