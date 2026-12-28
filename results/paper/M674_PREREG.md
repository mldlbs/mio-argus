# M674 预注册（非画布通用 GUI 任务族扩展：LibreOffice Calc 单元格编辑 + VS Code Ctrl+Shift+S 另存为对话框取消 + Firefox 复选框/下拉表单；冻结 M220 7,745 参数策略 + 通用反馈；0 训练/0 采集）

> 日期：2026-12-28（用户要求通用 GUI 覆盖非画布多应用多任务族；M672/M673 已 6 应用 live；本步扩展任务类型：表格单元格编辑、代码编辑器原生另存为对话框、浏览器复选框+下拉+提交）
> - `experiments/computer_use/m674_noncanvas_calc_vscode_controls.py`（复用 m672/m673 通用 helpers，冻结 M220 ranker）：
>   1. **LibreOffice Calc 26.8.4**：fresh profile `soffice.exe --calc` → 聚焦窗口 → Ctrl+V 剪贴板 token `M674_OK` → Enter → 捕获 UIA 候选并验证出现 `M674_OK`（单元格内容反馈）→ 杀自启进程；×3 trials。
>   2. **VS Code**：隔离 profile 打开 scratch 文件 → `set_focus` 确认前台 → Ctrl+Shift+S 打开原生另存为对话框（`#32770`）→ 通用 UIA 候选池冻结策略点击 `取消` → 验证对话框关闭、文件未变、UIA/像素恢复；×3 trials。
>   3. **Firefox 162.0.2**：profile `user.js` 预配置 + 本地离线 HTML（autofocus checkbox + select red/green/blue + Submit；JS onsubmit 设 `document.title='M674 '+checked+' '+color`）→ 聚焦前台 → 空格勾选 checkbox → Tab 到 select → End 选 blue → Tab 到 Submit → Enter → 验证窗口标题 `M674 true blue`；×3 trials。
> - **判定**：`674-ok` = ≥2 个 app live 成功（每 app 3 trials，至少 2/3）+ JSON/MD + check_status_numbers；失败/阻塞如实记录（不调参/不硬编码结果）；`partial` = 1 个 app；0 训练/0 采集；不触碰 GIMP/QGIS；只杀自启进程。

## 1. 边界
- 0 训练/0 采集；冻结 7,745 参数 M220 策略 + 通用 UIA/窗口/像素/文件/标题反馈；scratch 文件在 `artifacts/computer_use/m5v/noncanvas_m672/`；不宣称 10¹⁰ 打平或通用 GUI 全解。

## 2. 判定
- **674-ok**：≥2 app live 完成 + JSON/MD + check_status_numbers；**partial**：1 个 app；**fail**：不可恢复失败。
