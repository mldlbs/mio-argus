# M719 预注册（live screenshot-only 闭环第 3 次尝试：Esc 后移鼠标至中性位置修复 hover 残差 + 收紧成功判据；VLC 3 目标×3 trials；0 训练）

> 日期：2026-12-29（M718：pred_in_gt 6/9（媒体/视图 3/3、帮助 0/3），popup 反馈 9/9，但 Esc 后 pd_restore 0.186–0.274 统一偏大疑似鼠标悬停菜单项 hover/焦点残差；本步修复恢复判定）
> - `experiments/computer_use/m719_live_screenshot_restore_fixed.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 VLC 进程清理；保存 baseline/after/restore 截图）：
>   1. 同 M718 三目标 **`帮助(H) Alt+H`、`媒体(M) Alt+M`、`视图(I) Alt+I`** 各 3 trials。
>   2. 预测→点击→等 1.0s→通用反馈（popup 窗口/像素 pd_after>0.01）→**Esc + `pyautogui.moveTo(1280,720)` 移开鼠标悬停→等 0.8s**→记录 popup_after_esc、抓 restore 截图（保存）、pd_restore=pixdiff numpy。
>   3. **严格成功 = pred_in_gt_rect（目标定位正确）且 menu_opened_feedback 且 restored（无 popup 且 pd_restore<0.05）**；同时记录 operational_complete（menu_opened+restored，不要求 pred_in_gt）。
>   4. 输出 JSON/MD；判据 `719-ok` = ≥2/3 目标 ≥2/3 严格成功；若 restored 仍失败记录第 3 次边界并停止 screenshot-only live 任务族；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 VLC 进程；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **719-ok**：≥2/3 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用（记录边界）。
