# M730 预注册（跨三应用统一 live screenshot-only 闭环套件 v2：14 目标×3 trials=42 trials 单次会话 scorecard；冻结 M687 197k 全屏滑窗 + 通用反馈 + Esc/WM_CLOSE；0 训练）

> 日期：2026-12-29（M723 VLC 套件 6/7 目标 18/21 严格、M727 Writer 套件 3/3 目标 8/9 严格、M728 Calc 套件 3/3 目标 9/9 + M729 Calc round2 2/2 目标 6/6；本步单次会话统一 14 目标 scorecard 汇总跨三应用证据）
> - `experiments/computer_use/m730_crossapp_live_screenshot_suite_v2.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 VLC/soffice 进程与 temp profile 清理；保存截图）：
>   1. 目标（14 个，各 3 trials=42 trials）：
>      - VLC 6 严格目标：`媒体(M) Alt+M`、`视图(I) Alt+I`、`工具(S) Alt+S`、`播放(L) Alt+L`、`播放列表`、`字幕(T) Alt+T`；
>      - Writer 3：`查找与替换`、`打印`、`拼写`；
>      - Calc 5：`查找与替换`、`打印`、`拼写`、`直接导出为 PDF`、`打印预览`。
>   2. 每 trial 通用流程：启动对应应用（VLC `--no-video --no-playlist-autostart`；Writer/Calc `soffice --writer/--calc --norestore --nologo` 临时 UserInstallation）→聚焦/最大化→等 1.5–2s→关模板模态若有→鼠标 (1280,720)→真实 2560×1440 截图保存→UIA GT 矩形（角色 {MenuItem,Button}，仅离线分析）→冻结 M687 滑窗预测→pyautogui 点击→等 1.0–1.2s→通用反馈：新可见窗口（VLC Qt5QWindowPopup*；soffice pid 新窗非主窗非 tooltip）或 float32 pd_after>0.01→Esc→等 0.3–0.5s→对自己 soffice 残留新窗 WM_CLOSE→等 0.8s→鼠标中性→等 0.5–0.8s→抓 restore 截图保存→验证无新窗且 float32 pd_restore<0.05。
>   3. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；另报 operational_complete；输出统一 scorecard `m730_crossapp_live_screenshot_suite_v2.json`（按 app/目标 success/3、pred_in_gt、pd_after/pd_restore、infer、trial 秒；总严格/operational/restored/目标达标数）+ MD；判据 `730-ok` = ≥12/14 目标 ≥2/3 严格成功（预期 ~14/14，个别瞬态残差容忍）；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己启动进程/temp profile；仅关闭自己 soffice 新窗；VLC 不改配置；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **730-ok**：≥12/14 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
