# M722 预注册（live screenshot-only 闭环：`播放列表` GT 角色修正重跑 + 新目标 `字幕(T) Alt+T`；各 3 trials；冻结 M687 全屏滑窗 + 通用反馈；0 训练）

> 日期：2026-12-29（M721：工具/播放严格 3/3，播放列表严格 0/3 因 GT 查询限 MenuItem 但控件为 Button；本步修正角色并按计划新增字幕目标）
> - `experiments/computer_use/m722_screenshot_playlist_subtitle.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 VLC 进程清理；保存截图）：
>   1. 目标 = **`播放列表`**（GT UIA 查询角色 {MenuItem, Button}，文档化 Button 矩形 [0,49,62,22]）与 **`字幕(T) Alt+T`**（MenuItem），各 3 trials。
>   2. 同 M720/721：启动 VLC→聚焦/最大化→等 1.5s→鼠标 (1280,720)→真实截图→冻结 M687 滑窗预测→点击→等 1.0s→通用反馈（popup 窗口或 float32 pd_after>0.01；播放列表为 toggle button 无 popup 时以像素变化为准）→Esc→鼠标 (1280,720)→等 0.8s→float32 pd_restore<0.05 且无 popup→restored。
>   3. 严格成功 = pred_in_gt_rect（角色含 Button）且 menu_opened_feedback 且 restored；另报 operational_complete；输出 JSON/MD；判据 `722-ok` = 2/2 目标 ≥2/3 严格成功；否则 partial 记录诊断；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 VLC 进程；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **722-ok**：2/2 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
