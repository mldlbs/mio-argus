# M232 结果（仪器失败，不作策略结论）：3 步闭环 **0/6**——step3 的窗口枚举漏掉打开的 QDialog（候选池只有主窗 119 项，无 Cancel）

> 日期：2026-12-17　预注册：`M232_PREREG.md`（6 任务 3 步；strong ≥5/6、partial 4/6、fail ≤3/6；≤1/6 blocker）
> 成本：**0 采集**；M220 配方确定性 CPU 重训两次（第一次被中断 39.4s + 完成运行 56.5s，合计约 1.6 训练分钟）；完成运行脚本 2.78 分钟；今日训练预算约 **4.7/600 分钟**、采集 **1/2**。

---

## 1. 发生了什么（实现 bug：step3 候选池不是“所有 QGIS 窗口”）

- 完成运行（exit 0）结果：`full_three_step_success 0/6`；step1 选择 6/6、菜单打开 5/6；step2 选择 5/6、对话框打开 5/6；step3 `Cancel` 选择 **0/6**；恢复 6/6。
- **根因（仪器 bug）**：M232 脚本 step3 用 `pywinauto.Desktop(...).windows(visible_only=True)` 过滤 `process_id == QGIS pid`，但该枚举**没有返回刚打开的 QDialog 顶层窗口**：`step3.qgis_windows` 每个 trial 都只有 `[('Untitled Project — QGIS', 'QgisApp', ...)]`，`n_cands_all_qgis` 仅 119–156（主窗控件），`cancel_matches = []`（0 个 Cancel 候选）；但 step2 的 win32gui `visible_windows` 确实看到了新顶层窗口（例如 `Project Properties — CRS`、`Project Snapping Settings`、`Keyboard Shortcuts`、`Options — User Defined CRS`、`Raster Calculator`）。因此 step3 没有按预注册“所有 QGIS 进程可见顶层窗口 + 对话框 UIA 控件”执行；模型只能在主窗里排序，top1 出现 `Processing` / `12` / `0`，全部被 `safe_cancel` 拦截（未点击），随后 fallback WM_CLOSE 关闭对话框并恢复。
- 另：第 4 任务 Settings→Interface Customization… step1 菜单打开验证失败（`menu_open=false`），可能受前序 fallback/焦点残留影响，也记录在 JSON；5 个实际打开对话框的任务全在 step3 因候选池缺失 Cancel 而失败。
- **不作策略结论**：0/6 是仪器 bug 结果，不是模型不会点 Cancel；6/6 restore、bridge ping ok、无遗留窗口/对话框、屏幕恢复。

## 2. 判定与边界

- 预注册 stop rule 触发（≤1/6）→ 记 **blocker（instrument bug: step3 窗口枚举漏 QDialog）**；本轮 3 步策略能力未测到；
- 2 步能力已由 M229/M231 证明（14/14 strong）；M232 step1/step2 的 5/6 对话框打开也与之前一致（第 4 例 step1 打开失败需下轮修复后复测）；
- 0 采集、未重训 Florence；live 标签未进入训练；两次 refit 共 1.6 训练分钟已计。

## 3. 下一步（`M233`，修复 step3 观测后重测同 6 任务）

- 修 `all_qgis_candidates`：
  - 用 `win32gui.EnumWindows + win32process.GetWindowThreadProcessId == QGIS pid` 列出**所有可见顶层窗口 hwnd**（含 QDialog；M204/M232 的 `visible_windows` 已经能列出）；
  - 对每个 hwnd 用 `Desktop(backend='uia').window(handle=hwnd)`（失败则 `Application(backend='uia').connect(handle=hwnd).window(handle=hwnd)`）取其 UIA descendants（Button/CheckBox/ComboBox/Edit/RadioButton/TabItem/ToolButton/SplitButton 等），构建候选池；记录 `qgis_windows` 与候选数；
  - step3 指令与白名单不变（`Click the 'Cancel' button`，只点 clean_text==`cancel`）；点击后 1.0s 验证对话框 hwnd 消失；失败 fallback；
- 同 6 任务/同协议（menubar step1 过滤、2.5s step2 等待、确定性 M220 重训）；判据同 M232：完整 3 步 ≥5/6 strong、4/6 partial、≤3/6 fail；恢复必须 100%；log 对话框内所有按钮文本以便确认 Cancel 文本本地化；
- 0 采集、≤30 分钟、确定性重训 ~1 分钟；若修复后仍 ≤1/6 或恢复失败记 blocker；若 ≤3/6 记录边界；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v1.0 | M232 3-step 运行 0/6 但为仪器失败：pywinauto Desktop windows 漏掉 QDialog，step3 候选池只有主窗 119 项、0 个 Cancel 候选；step1/2 5/6 对话框打开、restore 6/6；blocker 记仪器 bug；下一步 M233 用 win32gui hwnd+process id 枚举全部 QGIS 窗口重测同 6 任务 |
