# M734 预注册（跨五应用统一 live screenshot-only 闭环套件 v3：VLC 6 + Writer 3 + Calc 5 + Impress 2 + Draw 2 = 18 目标×3 trials=54 trials 单次会话 scorecard；冻结 M687 197k 全屏滑窗 + 通用反馈 + Esc/WM_CLOSE；0 训练）

> 日期：2026-12-29（M730 三应用 14 目标 42/42 严格；M731 Impress PDF/打印 3/3 严格、拼写 side-effect 边界按 §5 放弃；M733 Draw（未见应用）PDF/打印 3/3 严格、图像 print-confusion 边界按 §5 剔除；本步单次会话统一 5 应用证据）
> - `experiments/computer_use/m734_crossapp_live_screenshot_suite_v3.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 VLC/soffice 进程与 temp profile 清理；保存截图）：
>   1. 目标（18 个，各 3 trials=54 trials）：VLC 6（`媒体(M) Alt+M`/`视图(I) Alt+I`/`工具(S) Alt+S`/`播放(L) Alt+L`/`播放列表`/`字幕(T) Alt+T`）、Writer 3（`查找与替换`/`打印`/`拼写`）、Calc 5（`查找与替换`/`打印`/`拼写`/`直接导出为 PDF`/`打印预览`）、Impress 2（`直接导出为 PDF`/`打印`；按 M731 主窗 UIA 检测 `模板` 并点击 `关闭` 关闭模板模态；已剔除 `拼写` 边界）、Draw 2（`直接导出为 PDF`/`打印`；按 M733 无模板模态；已剔除 `图像` 边界）。
>   2. 每 trial 流程：VLC 按 M730 run_vlc（`--no-video --no-playlist-autostart`、Qt5QWindowIcon、Qt5QWindowPopup* 或 float32 pd_after>0.01、Esc 关闭 popup、无新窗且 pd_restore<0.05）；Writer/Calc 按 M730 run_lo（临时 UserInstallation `soffice --writer/--calc --norestore --nologo`、SALFRAME、sleep 2+旧 close_template 检查、聚焦/最大化、2s、鼠标中性、截图、冻结 M687 滑窗预测、点击、1.2s、新窗或 pd_after>0.01、Esc、对残留自己 soffice 新窗 WM_CLOSE、无新窗且 pd_restore<0.05）；Impress/Draw 按 M731/M733 run_lo（sleep 4s 后主窗 UIA 捕获、`模板`/`Template` 标记时点击 `关闭(C)/关闭/Close/取消/Cancel` Button、记录 template_dialog 与 still_markers；其余流程同上）。
>   3. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；另报 operational_complete；输出 `m734_crossapp_live_screenshot_suite_v3.json` + MD；判据 `734-ok` = ≥16/18 目标 ≥2/3 严格成功（预期 18/18，个别瞬态容忍）；0 训练/0 采集；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己启动进程/temp profile；仅关闭自己 soffice 新窗；VLC 不改配置；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **734-ok**：≥16/18 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用（记录逐目标诊断）。
