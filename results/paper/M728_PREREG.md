# M728 预注册（第三应用 LibreOffice Calc live screenshot-only 闭环：`查找与替换`、`打印`、`拼写` 各 3 trials；冻结 M687 197k 全屏滑窗 + 通用窗口/float32 像素反馈 + Esc/WM_CLOSE；0 训练）

> 日期：2026-12-29（M727 Writer 套件 3/3 目标 8/9 严格 + VLC 6/7 目标 18/21 严格 = 两应用 9/10 目标；本步在第三应用 LibreOffice Calc 上测试同 3 个旧 vocab80 工具栏目标）
> - `experiments/computer_use/m728_live_screenshot_calc_suite.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 soffice 进程/temp profile 清理；保存截图）：
>   1. 目标 = **`查找与替换`、`打印`、`拼写`**（M679 Calc main 旧 vocab80 Button，预期工具栏位置同 Writer ~[539,48]/[177,48]/[572,48]），各 3 trials（9 trials）。
>   2. 每 trial 同 M727 但启动 `soffice --calc --norestore --nologo` 临时 profile：等 SALFRAME→关模板模态（若有）→聚焦/最大化→等 2s→鼠标 (1280,720)→真实截图→冻结 M687 滑窗预测→点击→等 1.2s→通用反馈：soffice pid 新可见窗（非主窗/非 tooltip）或 float32 pd_after>0.01→Esc→等 0.5s→残留自己 soffice 新窗 `PostMessage WM_CLOSE`→等 0.8s→鼠标中性→等 0.5s→无新窗且 float32 pd_restore<0.05。
>   3. 严格成功 = pred_in_gt 且 opened 且 restored；另报 operational；输出统一 scorecard `m728_calc_live_screenshot_suite_v1.json` + MD；判据 `728-ok` = 3/3 目标 ≥2/3 严格成功（否则 partial 记录第三应用边界）；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 soffice 进程/temp profile；仅关闭自己启动 soffice 新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **728-ok**：3/3 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
