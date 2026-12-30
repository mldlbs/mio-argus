# M746 预注册（6-checkpoint 均值 logits 集成 1,184,160 参数 ≤10⁸ guarded live screenshot-only 套件 v7：6 应用 23 目标×3=69 trials 单次会话；新增 VLC 帮助 + Writer 直接导出为 PDF；0 训练）

> 日期：2026-12-30（M740 2×197k 集成 20/21 目标 60/63 严格，唯一失败 Sumatra 打印 0/3；M745 capstone 后只读离线诊断：6-checkpoint 均值集成 m687+m689+m690+m693+m698+m702 在保存 M738 base 图上 client 掩码预测命中 Writer 直接导出为 PDF mean [162,66] in GT [144,48,33,35]（m689/m693/m702 单模型命中）与 VLC 帮助 mean [418,34] in GT [388,23,57,22]（m689/m702 单模型命中）；Sumatra 打印仍 OOD）
> - `experiments/computer_use/m746_6model_ensemble_suite_v7_guarded.py`（0 训练/0 采集；桌面探测失败 abort；**6 个冻结 checkpoint** 各 197,360 params 合计 1,184,160 ≤10⁸，vocab80 顺序 assert 相同：m687_crop_v5 / m689_crop_v5_seed1 / m690_crop_v7 / m693_crop_v8 / m698_crop_v10 / m702_crop_v11_dedup；平均像素级滑窗 logits 热图；决策只用截图+热图+前台窗口 client 几何，不用 GT/UIA（Impress 模板关闭除外）；仅自己进程/temp profile/temp PDF 清理；保存截图）：
>   1. 目标（23 个，各 3 trials=69 trials）：VLC 7（**帮助(H) Alt+H** + 媒体/视图/工具/播放/播放列表/字幕）、Writer 4（**直接导出为 PDF** + 查找与替换/打印/拼写）、Calc 5（查找与替换/打印/拼写/直接导出为 PDF/打印预览）、Impress 2（直接导出为 PDF/打印）、Draw 3（直接导出为 PDF/打印/图像）、SumatraPDF 2（打开/打印）。
>   2. 流程沿用 M740 已验证 guarded 实现：每模型滑窗 raw_max stride 128×96 热图 → 平均 6 模型 → 统一 client-area 掩码（GetClientRect+ClientToScreen 内缩 2px 掩码后 argmax，记录 raw 无掩码 xy 与 pred_in_client；仅 client 内点击，pred 外不点击 out_of_client no click guard_violation）→ VLC run_vlc / Writer/Calc/Impress/Draw run_lo（Impress 主窗 UIA 模板关闭）/ Sumatra run_sumatra（临时最小 PDF）→ 通用新窗/Qt popup/float32 pd_after>0.01 反馈 → Esc + 自己新窗 WM_CLOSE → 无自己新窗且 pd_restore<0.05 → 点击前后可见顶层窗口快照检测非自己新窗 guard → own processes/temp profiles/temp PDF 清理；GT 角色 {Button,MenuItem} 离线。
>   3. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；输出 `m746_6model_ensemble_suite_v7_guarded.json` + MD；判据 `746-ok` = **≥21/23 目标 ≥2/3 严格成功 且 guard_violations=0 且无非自己新窗**（预期 22/23 目标：M740 20/21 + VLC 帮助 3/3 + Writer PDF 3/3；strict 66/69、operational 66/69、restored 69/69；SumatraPDF 打印 0/3 边界如实计入；若 Writer PDF/VLC 帮助 live 失败如实记录并保留 M740 主证据）；0 训练/0 采集；预计 ~21–24min live；10¹⁰ 仍本地不可用/离线 boundary 未测；不宣称 screenshot-only 通用 GUI 已解。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅点击前台 app client 矩形内；仅自己进程/temp profile/temp PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **746-ok**：≥21/23 目标 ≥2/3 严格成功 + guard_violations=0 + 无非自己新窗 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用/边界 live 失败（记录逐目标诊断并保持 M740 为主证据）。
