# M704 预注册（M703 修复后 live 重跑：Impress client-rect 相对坐标+逐字符输入 / Firefox 仅 Edit 搜索框 / VS Code 命令面板 Save As + 稳定化；0 训练；3 trials/任务）

> 日期：2026-12-29（M703 partial 0/3 均为可定位实现问题：Impress 固定屏幕坐标+F2 未落地文字；Firefox 误选 Search TabItem；VS Code Ctrl+Shift+S 未弹窗+基线 UIA 不稳；本步修复后重跑）
> - `experiments/computer_use/m704_live_newapps_fixed.py`（0 训练；冻结 M220 7.7k ranker + 通用反馈；桌面探测失败则 abort；仅自己进程/临时 profile 清理）：
>   1. **Impress**：`win32gui.GetClientRect+ClientToScreen` 计算客户区坐标；点击客户区中心聚焦→`F2`→点击客户区 (0.45,0.40)→`pyautogui.write("M703_OK", interval=0.06)`→Esc→Ctrl+S→另存为 `.odp`（粘贴全路径）→验证 zip `content.xml` 含 M703_OK。
>   2. **Firefox about:preferences**：只从 `control_type=="Edit"` 候选（宽>180、y<350）中选搜索框（文本含 search/搜索/find 优先，否则最宽顶部 Edit；排除 TabItem/Button）；M.click_text([search]) 或直接 rect 回退点击→粘贴 `tracking`→验证 UIA 新增/含 track 文本/pd 变化→Ctrl+A Backspace 清除→Esc→验证恢复（pd<0.05 且 UIA 差 0）。
>   3. **VS Code Save As**：窗口客户区相对点击编辑区→Ctrl+Shift+P→粘贴 `Save As`→Enter→等 #32770 另存为（M674 路径）→M.click_text 点 Cancel→通用 UIA 稳定化（轮询 (added,removed,count) 连续 3 次相同或最多 12 轮×0.8s）→严格恢复（对话框关闭、note 未变、uia_added/removed==0、pd<0.05）；记录稳定轮询与残差。
>   4. 判定 `704-ok` = 至少 2/3 任务达到 ≥2/3 成功且恢复核对通过；否则 `partial`；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己启动进程与临时 profile；不 kill explorer.exe；GIMP/QGIS 不触碰。

## 2. 判定
- **704-ok**：≥2/3 任务 ≥2/3 成功+恢复 + JSON/MD + check_status_numbers；**partial**：不足或桌面不可用。
