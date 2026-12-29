# M720 预注册（live screenshot-only 闭环 float32 pixdiff 修复确认重跑：VLC 帮助/媒体/视图各 3 trials；0 训练）

> 日期：2026-12-29（M719：脚本 uint8 pixdiff 回绕 bug 报 restored 0/9，但保存截图 float32 后验 mean|Δ| 0.0396–0.0412 <0.05 → 恢复实际 9/9；pred_in_gt 6/9（媒体/视图 3/3，帮助 0/3）；本步正式重跑确认）
> - `experiments/computer_use/m720_live_screenshot_float32_confirm.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 VLC 进程清理；保存截图）：
>   1. 同 M719 三目标 `帮助(H) Alt+H`、`媒体(M) Alt+M`、`视图(I) Alt+I` 各 3 trials；真实 2560×1440 截图 → 冻结 M687 滑窗预测→点击→等 1.0s→通用反馈（popup/Qt5QWindowPopup* 或像素变化，**pd 用 `np.asarray(shot, dtype=np.float32)`**）→Esc→移鼠标 (1280,720)→等 0.8s→抓 restore 截图→float32 pd_restore。
>   2. **严格成功 = pred_in_gt_rect 且 menu_opened_feedback 且 restored（无 popup + pd_restore<0.05）**；另报 operational_complete（不要求 pred_in_gt）。
>   3. 输出 JSON/MD；判据 `720-ok` = ≥2/3 目标 ≥2/3 严格成功（预期媒体/视图 3/3，帮助 0/3 模型边界；restored 9/9）；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 VLC 进程；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **720-ok**：≥2/3 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
