# M727 预注册（LibreOffice Writer live screenshot-only 闭环套件 v1：3 目标×3 trials 统一 scorecard；冻结 M687 197k 全屏滑窗 + 通用窗口/float32 像素反馈 + Esc/WM_CLOSE；0 训练）

> 日期：2026-12-29（M724/M725/M726 分别验证 Writer 3 目标各 3/3 严格（查找与替换/打印/拼写）；本步单次会话统一跑可复现 scorecard，与 VLC 套件 v1 6/7 目标 18/21 并列跨应用证据）
> - `experiments/computer_use/m727_writer_live_screenshot_suite_v1.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 soffice 进程/temp profile 清理；保存截图）：
>   1. 目标 = **`查找与替换`**（[506,48,33,35]）、**`打印`**（[177,48,33,35]）、**`拼写`**（[539,48,33,35]），各 3 trials（共 9 trials）。
>   2. 每 trial：临时 UserInstallation `soffice --writer --norestore --nologo`→等 SALFRAME→关模板模态（若有）→聚焦/最大化→等 2s→鼠标 (1280,720)→真实截图保存→UIA GT（角色 {Button,MenuItem} 仅离线）→冻结 M687 滑窗预测→点击→等 1.2s→通用反馈：soffice pid 新可见窗（非主窗/非 tooltip）或 float32 pd_after>0.01→Esc→等 0.5s→若仍有自己 soffice 新窗则 `PostMessage WM_CLOSE` 关闭→等 0.8s→鼠标中性→等 0.5s→无新窗且 float32 pd_restore<0.05。
>   3. 严格成功 = pred_in_gt 且 opened 且 restored；另报 operational；输出统一 scorecard `m727_writer_live_screenshot_suite_v1.json`（每目标 success/3、pred_in_gt、pd_after/pd_restore、wins_esc/closed、infer、trial 秒；总严格/operational/restored/目标达标数）+ MD；判据 `727-ok` = 3/3 目标 ≥2/3 严格成功（预期 9/9）；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 soffice 进程/temp profile；仅关闭自己启动 soffice 的新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **727-ok**：3/3 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
