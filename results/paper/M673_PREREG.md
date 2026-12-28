# M673 预注册（非画布通用 GUI 扩展：LibreOffice Writer + SumatraPDF + Firefox 本地表单；冻结 M220 7,745 参数策略 + 通用 UIA/窗口/文件反馈；0 训练/0 采集）

> 日期：2026-12-28（用户指出通用 GUI 不止画布/记事本；M672 已完成 Notepad++/VS Code/VLC 3 应用 8/9 live；本步扩到办公文档、PDF 阅读器、浏览器表单）
> - `experiments/computer_use/m673_noncanvas_office_browser.py`（复用 m672 通用 helpers + 冻结 M220 候选排序器，无 app 特定硬编码坐标/规则）：
>   1. **LibreOffice Writer 26.8.4**（fresh profile `soffice.exe --writer`）：冻结策略点击 `文件(F)` 菜单 → 在 UIA 菜单项中找安全对话框项（优先 `属性`/`属性...`，备选 `另存为`/`另存为...`，文本规范化匹配快捷键）→ 出现对话框 → 冻结策略点击 `取消` → 验证对话框关闭、主窗 UIA 差异 0、像素恢复 pd<0.05；×3 trials；仅杀自启 soffice 进程树。
>   2. **SumatraPDF 3.6.1**：生成 2 页离线 local PDF（`artifacts/computer_use/m5v/noncanvas_m672/m673_2page.pdf`）→ 启动 SumatraPDF → 冻结策略点击 `下一页 (N)` 按钮 → 验证 UIA 页码由 `/ 1` 变 `/ 2` → 点击 `上一页 (P)` → 验证回到 `/ 1`；×3 trials；仅杀自启进程。
>   3. **Firefox 162.0.2**（修复 M672 window_not_found：按启动前 Firefox pid 基线捕获重派生新进程窗口，class `MozillaWindowClass`）：打开本地离线 HTML 表单 `m673_form.html`（input + Submit，JS onsubmit 不改页面跳转，仅将 `document.title` 设为 `M673 submitted <value>` 并写 DOM）→ 点击页面空白聚焦→Tab 聚焦输入框→剪贴板粘贴 token `M673_OK`→Enter 提交→验证窗口标题包含 `M673_OK`；×3 trials；关闭仅本 trial 新 Firefox 进程（保留用户既有进程）。
> - **判定**：`673-ok` = ≥2 个新非画布 app live 完成（每 app 3 trials）+ probe/JSON/MD + check_status_numbers 通过；失败/阻塞如实记录（不调参/不硬编码任务结果）；`partial` = 1 个新 app live；0 训练/0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰ 或通用 GUI 全解。

## 1. 边界
- 0 训练/0 采集；冻结 7,745 参数 M220 策略 + 通用反馈；只杀自启进程；scratch 文件在 `artifacts/computer_use/m5v/noncanvas_m672/`；不改变系统/其他应用状态。

## 2. 判定
- **673-ok**：probe + ≥2 新 app live 完成 + JSON/MD + check_status_numbers；**partial**：1 个新 app live；**fail**：不可恢复失败。
