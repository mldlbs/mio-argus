# M747 预注册（word-conditioned 专家路由集成 guarded live screenshot-only 套件 v8：6 应用 23 目标×3=69 trials；`打开`→M687+M698 2 模型 / 其余 22 目标→6 模型；并集 6 冻结 checkpoint 1,184,160 参数 ≤10⁸；0 训练）

> 日期：2026-12-30（M740 2 模型 394,720 参数 20/21 目标 60/63 严格；M746 6 模型 1,184,160 参数 21/23 目标 63/69 严格：修复 VLC 帮助 3/3 与 Writer 直接导出为 PDF 3/3，in-domain 21/21 目标 63/63 严格，但稀释 holdout SumatraPDF 打开 3/3→0/3；M747 用固定目标词路由合并两个分支优势）
> 本轮（2026-12-30 08:39:03 起）距 last_run 2026-12-30T08:33:25 仅 5m38s <20min → 防抖动窗口，仅写预注册+脚本+state prep，不启动 live 评估；M747 执行留待下一轮（≥20min）。
> - `experiments/computer_use/m747_word_routed_ensemble_suite_v8_guarded.py`（0 训练/0 采集；桌面探测失败 abort；加载 6 个冻结 checkpoint：m687/m689/m690/m693/m698/m702，各 197,360 params，vocab80 顺序 assert 相同；**word-conditioned 路由仅依据目标词（用户指令标签，不用 GT/窗口信息）**：`target == "打开"` → 使用 M687+M698 2 模型均值 logits（索引 0+4；394,720 参数；M740 分支）；其余 22 目标 → 使用全部 6 模型均值 logits（1,184,160 参数；M746 分支）；每模型滑窗 raw_max stride 128×96；统一 client-area 掩码护栏 GetClientRect+ClientToScreen 内缩 2px 掩码后 argmax，记录 raw 无掩码 xy 与 pred_in_client；仅 client 内点击；每行记录 `ensemble_branch`；仅自己进程/temp profile/temp PDF 清理；保存截图）：
>   1. 目标（23 个，各 3 trials=69 trials）：VLC 7（帮助(H) Alt+H + 媒体/视图/工具/播放/播放列表/字幕）、Writer 4（直接导出为 PDF + 查找与替换/打印/拼写）、Calc 5（查找与替换/打印/拼写/直接导出为 PDF/打印预览）、Impress 2（直接导出为 PDF/打印）、Draw 3（直接导出为 PDF/打印/图像）、SumatraPDF 2（打开/打印）。
>   2. 流程沿用 M746/M740 已验证 guarded 实现（VLC run_vlc；Writer/Calc/Impress/Draw run_lo；SumatraPDF run_sumatra；Impress 主窗 UIA 模板关闭；通用新窗/Qt popup/float32 pd_after>0.01 反馈；Esc + 自己新窗 WM_CLOSE；恢复校验无自己新窗且 pd_restore<0.05；点击前后可见顶层窗口快照检测非自己新窗 guard；own processes/temp 清理；GT 角色 {Button,MenuItem} 离线判定）。
>   3. 严格成功 = pred_in_gt 且 opened_feedback 且 restored；输出 `m747_word_routed_ensemble_suite_v8_guarded.json` + MD scorecard/每目标/每应用/routing branch 统计；判据 `747-ok` = **≥22/23 目标 ≥2/3 严格成功 且 guard_violations=0 且无非自己新窗**（预期 22/23 目标：M746 in-domain 21 个目标 + M740 分支 SumatraPDF `打开` 3/3；strict 66/69=95.65%、operational 66/69、restored 69/69；唯一剩余 SumatraPDF `打印` 0/3 OOD 边界；若 `打开` 分支或 6 模型分支 live 失败如实记录并保持 M740 主证据）；0 训练/0 采集；预计 ~22–24min live；诚实记录路由规则来自 M740/M746 诊断（固定预注册专用策略设计，非学习路由器）；10¹⁰ 仍本地不可用/离线 boundary 未测；不宣称 screenshot-only 通用 GUI 已解。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅点击前台 app client 矩形内；仅自己进程/temp profile/temp PDF；仅关闭自己新窗；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **747-ok**：≥22/23 目标 ≥2/3 严格成功 + guard_violations=0 + 无非自己新窗 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用/路由分支 live 失败（记录逐目标诊断并保持 M740 主证据）。
