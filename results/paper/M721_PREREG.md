# M721 预注册（live screenshot-only 闭环在新 3 个 VLC 目标上复现：工具/播放/播放列表，各 3 trials；冻结 M687 全屏滑窗 + 通用反馈；0 训练）

> 日期：2026-12-29（M720：float32 修复后冻结 M687 197k screenshot-only 闭环 2/3 目标达标：媒体/视图 3/3、帮助 0/3、restored 9/9；本步在 3 个新目标上复现验证可重复性）
> - `experiments/computer_use/m721_live_screenshot_more_targets.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 VLC 进程清理；保存截图）：
>   1. 目标 = VLC 主窗旧 vocab80 菜单项 **`工具(S) Alt+S`、`播放(L) Alt+L`、`播放列表`**，各 3 trials。
>   2. 每 trial：启动 VLC→聚焦/最大化→等 1.5s→移鼠标 (1280,720)→抓真实 2560×1440 baseline 截图并保存→UIA 记录目标 GT 矩形（仅分析）→冻结 M687 滑窗预测→点击→等 1.0s→通用反馈：popup 窗口或 float32 像素 pd_after>0.01→Esc→移鼠标 (1280,720)→等 0.8s→抓 restore 截图保存→float32 pd_restore→验证无 popup 且 pd_restore<0.05。
>   3. 严格成功 = `pred_in_gt_rect` 且 `menu_opened_feedback` 且 `restored`；另报 operational_complete；输出 JSON/MD；判据 `721-ok` = ≥2/3 目标 ≥2/3 严格成功；否则 partial 记录预测/恢复诊断；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 VLC 进程；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **721-ok**：≥2/3 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
