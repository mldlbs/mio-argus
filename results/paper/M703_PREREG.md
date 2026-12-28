# M703 预注册（非画布通用 GUI live 闭环扩展：Impress / Firefox Preferences / VS Code 命令面板严格恢复；冻结 M220 7.7k UIA 排序器 + 通用反馈；0 训练；桌面 live 评估 3 trials/任务）

> 日期：2026-12-29（M702 去重 GT 负结果、M699–M701 OCR 边界后按 stop_rule 转向 live UIA/闭环通用 GUI 新应用任务）
> - `experiments/computer_use/m703_noncanvas_live_newapps.py`（0 训练；冻结 M220 7,745 参数 UIA 候选排序器 `M20.build_training_rows()` 评估模式 + 通用 UIA/窗口/像素/文件/标题反馈；开场 `pyautogui.screenshot()` 桌面探测失败则 abort；仅自己启动进程/临时 profile 清理，不触碰 explorer.exe/GIMP/QGIS）：
>   1. **LibreOffice Impress**（3 trials）：临时 UserInstallation `--impress --norestore --nologo`，最大化/焦点；F2 文本框→点击幻灯片区→输入 `M703_OK`→Esc；Ctrl+S → 原生 Save As 对话框（#32770）→ 文件名框粘贴 `m703_t{trial}.odp` 路径→Enter；等待保存→验证文件存在且 `content.xml` 含 `M703_OK`；关闭进程树并按 marker 清理临时 profile/文件；记录 foreground/对话框/保存/内容命中/耗时。
>   2. **Firefox about:preferences 搜索**（3 trials）：临时 profile（同 M696 user.js）启动 `about:preferences`；UIA 候选找搜索框（Find in Settings/Search/搜索 文本候选，或顶部宽 Edit 几何回退）；焦点窗口后点击搜索框（M.click_text 冻结 ranker 选择该候选）→ 输入 `tracking`→等待 1.2s→UIA 后状态验证出现新文本/变化（新增候选或含 track 文本或像素变化）；Ctrl+A 清除→Esc；记录搜索前/后 UIA 差异、像素 diff、恢复指标；仅按 temp profile marker 关闭新 Firefox PID。
>   3. **VS Code 命令面板 / Save As 严格恢复**（3 trials）：临时 user-data-dir + scratch note 启动；焦点/最大化；**通用 UIA 稳定反馈**：等待 UIA (text,rect) 集合连续 2 次轮询（间隔 0.7s）不变作为基线；Ctrl+Shift+S 弹出 Save As #32770 → M.click_text 冻结 ranker 点 Cancel → 等待对话框关闭 + UIA 稳定（最多 8s）；验证对话框关闭、note 文件未变、稳定后 UIA 与基线差为 0（uia_added==0, removed==0）、像素 pd<0.05；记录稳定轮询次数/残差；清理进程树+temp profile。
>   4. 每任务汇总 success/3、错误、恢复核对；输出 `results/computer_use/m703_noncanvas_live_newapps.json` + MD；0 训练/0 采集；判定 `703-ok` = 至少 2/3 任务达到 ≥2/3 成功且至少 2 项恢复验证通过；`partial` 否则；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集/低隐私 scratch 临时文件）；仅自己启动进程与临时 profile；不 kill explorer.exe；GIMP/QGIS 不触碰；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **703-ok**：≥2/3 任务成功 ≥2/3 且恢复核对通过 + JSON/MD + check_status_numbers；**partial**：桌面不可用/不足。
