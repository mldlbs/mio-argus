# M718 预注册（M717 修复 + 多目标 live screenshot-only 闭环试点：VLC `帮助/媒体/视图` 各 3 trials；冻结 M687 全屏滑窗 + 通用 popup/像素反馈；0 训练）

> 日期：2026-12-29（M717：预测 0/3 在帮助 GT；pixdiff 入参 PIL Image bug 中断闭环；本步修复入参为 numpy 数组并保存截图，测试 3 个 VLC 菜单目标）
> - `experiments/computer_use/m718_live_screenshot_only_multitarget.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197,360 参数全屏滑窗 raw_max stride 128×96；决策不用 UIA 候选；仅自己 VLC 进程清理；不改配置）：
>   1. 目标 = VLC 主窗旧 vocab80 菜单项 **`帮助(H) Alt+H`、`媒体(M) Alt+M`、`视图(I) Alt+I`**，各 3 trials。
>   2. 每 trial：启动 `vlc --no-video --no-playlist-autostart`→聚焦/最大化→等 1.5s→抓真实 2560×1440 截图并保存 `artifacts/.../m717_scratch/m718_{target}_t{trial}.png`；抓 UIA 记录目标 GT 矩形（仅分析）；冻结 M687 全屏滑窗预测目标词全局 argmax→点击→等 1.0s→通用反馈：新 popup 窗口（class 含 Qt5QWindowPopup）或像素 pd_after>0.01（`M247.pixdiff(np.asarray(after), np.asarray(base))`，修复 M717 bug）→Esc→等 0.8s→验证无 popup 且 pd_restore<0.05。
>   3. 记录 pred/GT/pred_in_gt/infer/pd_after/popup/pd_restore/restored/trial 秒；输出 JSON/MD；判据 `718-ok` = ≥2/3 目标 ≥2/3 成功（完整点击+反馈+恢复）；否则 partial 并记录 screenshot-only live 边界；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 VLC 进程；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **718-ok**：≥2/3 目标 ≥2/3 成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
