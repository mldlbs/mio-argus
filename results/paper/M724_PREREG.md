# M724 预注册（跨应用扩展：LibreOffice Writer 主窗 live screenshot-only 闭环——`直接导出为 PDF`、`查找与替换` 各 3 trials；冻结 M687 197k 全屏滑窗 + 通用窗口/float32 像素反馈；0 训练）

> 日期：2026-12-29（M723 VLC 套件 6/7 目标 18/21 严格；本步把 screenshot-only live 闭环扩展到第二应用 LibreOffice Writer 主窗（M679 训练屏幕，旧 vocab80 工具栏按钮））
> - `experiments/computer_use/m724_live_screenshot_writer_crossover.py`（0 训练/0 采集；桌面探测失败 abort；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；决策不用 UIA；仅自己 soffice 进程树/temp profile 清理；不改配置）：
>   1. 目标 = **`直接导出为 PDF`**（M679 Writer main Button [144,48,33,35]）与 **`查找与替换`**（Button [539,48,33,35]），各 3 trials。
>   2. 每 trial：临时 `-env:UserInstallation=file:///...` 启动 `soffice --writer --norestore --nologo`→等 SALFRAME 35s→若出现 `选择模板` 类模态窗先关闭（记录）→聚焦/最大化→等 2s→鼠标 (1280,720)→抓真实 2560×1440 截图保存→UIA 记录目标 GT（角色 {Button, MenuItem} 仅离线分析）→冻结 M687 滑窗预测→点击→等 1.2s→通用反馈：soffice pid 新可见窗口（非主窗、标题非空）或 float32 pd_after>0.01→Esc→鼠标 (1280,720)→等 0.8s→验证无新窗口且 float32 pd_restore<0.05。
>   3. 严格成功 = `pred_in_gt_rect` 且 `menu_opened_feedback` 且 `restored`；另报 operational_complete；输出 JSON/MD；判据 `724-ok` = 2/2 目标 ≥2/3 严格成功（否则 partial 记录跨应用边界）；0 训练/0 采集；不宣称 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己 soffice 进程/temp profile；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **724-ok**：2/2 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
