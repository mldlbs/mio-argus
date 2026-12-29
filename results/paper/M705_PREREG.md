# M705 预注册（M703/M704 live 新应用任务第 3 次尝试：关 Impress 模板模态框 / Firefox 恢复判据记录动态残差 / VS Code 基线先 UIA 稳定化；0 训练；3 trials/任务）

> 日期：2026-12-29（M704：Firefox 功能成功视觉恢复 pd 0.002 仅 1 UIA 动态残差；VS Code Save As 全流程正常但基线早于 Chat 面板异步加载 54 元素；Impress 根因=启动模态 `选择模板` 对话框阻塞编辑；本步为同一动作第 3 次尝试，若仍 <2/3 任务成功按 §5 放弃任务族）
> - `experiments/computer_use/m705_live_newapps_third.py`（0 训练；冻结 M220 ranker + 通用反馈；桌面探测失败 abort；仅自己进程/临时 profile 清理）：
>   1. **Impress**：启动 `--impress` 临时 profile → 枚举新可见窗口，识别标题含 `选择模板`/`Select a Template`/`模板`/`Template` 的模态框（或任意新对话框）→ UIA 按钮 `关闭(C)/关闭/Close/Cancel` 或 Esc 关闭并记录 → 主窗聚焦/最大化→点击客户区中心→F2→点击 (0.45,0.40)→`pyautogui.write("M703_OK", interval=0.06)`→Esc→Ctrl+S→粘贴 `.odp` 全路径→验证 zip content.xml 含 M703_OK。
>   2. **Firefox about:preferences**：同 M704 Edit-only 搜索流程（type tracking、验证 tracking 命中/UIA 变化；Ctrl+A Backspace + Esc 清除）；恢复判据：`pd_restore<0.05` 且 `restore_uia_removed==0` 且设置导航 TabItem 标签集合不变 且 `restore_uia_added<=2`（记录 added 样本文本）；先等 1.0s 再捕获恢复状态。
>   3. **VS Code**：启动后先 **基线 UIA 稳定化**（轮询完整 (text,rect) 集合直到连续 3 次相同，最多 20 轮×0.8s），再捕获 base/base_shot（覆盖异步 Chat/Copilot 面板加载）；Ctrl+Shift+P→粘贴 `Save As`→Enter→等 #32770→M.click_text Cancel→任务后稳定化（(added,removed,count) 连续 3 次相同或 12 轮×0.8s）→严格恢复（对话框关闭、file unchanged、uia_added==0、uia_removed==0、pd<0.05）。
>   4. 判定 `705-ok` = ≥2/3 任务达到 ≥2/3 成功且恢复核对通过；否则 `partial`，按 §5 放弃这些任务族并换路；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己启动进程与临时 profile；不 kill explorer.exe；GIMP/QGIS 不触碰。

## 2. 判定
- **705-ok**：≥2/3 任务 ≥2/3 成功+恢复 + JSON/MD + check_status_numbers；**partial**：不足（记录边界并放弃任务族）。
