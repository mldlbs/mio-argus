# M723 预注册（live screenshot-only VLC 闭环套件 v1：7 目标×3 trials 统一 scorecard；冻结 M687 197k 全屏滑窗 + 通用 popup/float32 像素反馈；0 训练）

> 日期：2026-12-29（M720–M722 分别验证 VLC 7 个旧词表目标中 6/7 严格 3/3、operational/restored 24/24；本步单次会话统一跑 7 目标 scorecard 可复现）
> - `experiments/computer_use/m723_live_screenshot_vlc_suite_v1.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 VLC 进程清理；保存截图）：
>   1. 目标 = **`帮助(H) Alt+H`、`媒体(M) Alt+M`、`视图(I) Alt+I`、`工具(S) Alt+S`、`播放(L) Alt+L`、`播放列表`、`字幕(T) Alt+T`** 各 3 trials（共 21 trials）。
>   2. 每 trial 同 M720–M722：启动 VLC→聚焦/最大化→等 1.5s→鼠标 (1280,720)→真实 2560×1440 截图保存→UIA 记录目标 GT 矩形（角色 {MenuItem, Button} 仅离线分析）→冻结 M687 滑窗预测→点击→等 1.0s→通用反馈：popup 窗口或 float32 pd_after>0.01→Esc→鼠标 (1280,720)→等 0.8s→抓 restore 截图保存→float32 pd_restore<0.05 且无 popup→restored。
>   3. 严格成功 = `pred_in_gt_rect` 且 `menu_opened_feedback` 且 `restored`；另报 operational_complete；输出统一 scorecard `m723_live_screenshot_vlc_suite_v1.json`（每目标 success/3、operational、pred_in_gt、pd_after/pd_restore、infer、trial 秒；总严格/operational/restored/目标达标数）+ MD；判据 `723-ok` = ≥6/7 目标 ≥2/3 严格成功；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 VLC 进程；不改配置；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **723-ok**：≥6/7 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
