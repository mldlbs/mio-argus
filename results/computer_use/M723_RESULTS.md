# M723 结果：live screenshot-only VLC 闭环套件 v1 **723-ok（6/7 目标 ≥2/3 严格成功；严格 18/21；operational 21/21；restored 21/21；161.7s，0 训练/0 采集）**——单次会话 7 个旧词表目标各 3 trials（冻结 M687 197k 全屏滑窗，无 UIA 候选决策；float32 像素/popup 反馈）：媒体/视图/工具/播放/播放列表/字幕 各 3/3 严格成功；帮助 0/3（预测邻近区域，模型混淆边界）；所有 21 trial 菜单/按钮操作反馈成功且 Esc+鼠标中性后恢复（pd_restore 0.0331–0.0423 <0.05，无 popup）

> 日期：2026-12-29（M720–M722 分别验证 6/7 目标后统一 scorecard；预注册 `M723_PREREG.md`；桌面 OK；仅自己 VLC 进程清理；截图保存 `m723_*`）
> 成本：0 训练/0 采集；live 161.7s（每 trial 7.3–8.0s）；infer 0.45–0.73s/次。

## 1. 统一 scorecard（`experiments/computer_use/m723_live_screenshot_vlc_suite_v1.py` → `results/computer_use/m723_live_screenshot_vlc_suite_v1.json`）
| 目标（VLC 主窗） | GT 矩形/角色 | 预测 xy | pred_in_gt（严格成功） | pd_after / popup | pd_restore | operational/restored | infer |
|---|---|---|---:|---|---:|---:|---:|
| `帮助(H) Alt+H` | [388,23,57,22] MenuItem | [142,38] | **0/3** | 0.2118–0.2123；popup=1 | 0.0407–0.0416 | 3/3 / 3/3 | 0.45–0.73s |
| **`媒体(M) Alt+M`** | [0,23,60,22] MenuItem | [38,38] | **3/3** | 0.7778–0.7796；popup=1 | 0.0406–0.0423 | 3/3 / 3/3 | 0.45–0.47s |
| **`视图(I) Alt+I`** | [336,23,52,22] MenuItem | [366,34] | **3/3** | 0.4665–0.4668；popup=1 | 0.0403–0.0406 | 3/3 / 3/3 | 0.45–0.46s |
| **`工具(S) Alt+S`** | [281,23,55,22] MenuItem | [310,38] | **3/3** | 0.5300–0.5301；popup=1 | 0.0400–0.0411 | 3/3 / 3/3 | 0.45–0.47s |
| **`播放(L) Alt+L`** | [60,23,54,22] MenuItem | [90,34] | **3/3** | 0.4340–0.4346；popup=1 | 0.0404–0.0407 | 3/3 / 3/3 | 0.46s |
| **`播放列表`** | [0,49,62,22] Button | [30,62] | **3/3** | 0.0369–0.0372；popup=0(toggle) | 0.0331–0.0340 | 3/3 / 3/3 | 0.45–0.48s |
| **`字幕(T) Alt+T`** | [226,23,55,22] MenuItem | [258,38] | **3/3** | 0.0979–0.0985；popup=1 | 0.0406–0.0409 | 3/3 / 3/3 | 0.46–0.47s |
| **合计** | — | — | **18/21（6/7 目标达标）** | operational 21/21 | 全 <0.05 | **21/21** | — |
- 结论：① 冻结 M687（197,360 参数）screenshot-only 全屏滑窗 + 通用 popup/float32 像素反馈 live 闭环在单次会话 7 目标上达 **6/7 目标 3/3 严格成功、18/21 严格**，operational/restored 全 21/21；② `帮助` 目标 0/3（pred [142,38] 落在邻近音频/视频区域）是稳定模型混淆边界（M715/M718/M720/M723 均一致）；③ `播放列表` toggle 按钮以像素变化（pd_after≈0.037>0.01）判定操作成功、恢复 pd≈0.033；④ 恢复残差 pd_restore 0.0331–0.0423 均 <0.05（VLC 渲染/焦点微差，已记录）；infer 0.45–0.73s，每 trial ~7.7s（含启动/等待/恢复）。
- 诚实边界：单应用 VLC 主窗静态截图任务；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M724，0 训练；live 桌面 2 目标×3 trials；预注册）
- **跨应用扩展：LibreOffice Writer 主窗 live screenshot-only 闭环**：在新应用（Writer）上测试冻结 M687 全屏滑窗（旧 vocab80，M679 Writer main 训练过）对两个工具栏按钮目标 **`直接导出为 PDF`**（[144,48,33,35]）与 **`查找与替换`**（[539,48,33,35]）各 3 trials：启动 `soffice --writer` 临时 profile→聚焦/最大化→等 2s→鼠标中性→真实截图→冻结 M687 滑窗预测→点击→等 1.2s→通用反馈：新窗口（soffice pid 新可见窗口/对话框）或 float32 pd_after>0.01→Esc→鼠标中性→等 0.8s→无新窗口且 float32 pd_restore<0.05；GT 角色 {Button,MenuItem} 仅离线分析；严格成功 = pred_in_gt 且 opened 且 restored；判据 `724-ok` = 2/2 目标 ≥2/3 严格成功（至少 1/2 则 partial 记录跨应用边界）；0 训练/0 采集；仅自己 soffice 进程与 temp profile 清理；不触碰 explorer/GIMP/QGIS。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M723：live screenshot-only VLC 套件 v1 **723-ok 6/7 目标 18/21 严格、operational/restored 21/21**（媒体/视图/工具/播放/播放列表/字幕 各 3/3；帮助 0/3 模型混淆边界；pd_restore 0.0331–0.0423；infer 0.45–0.73s；161.7s 0 训练/0 采集；下一步 M724 跨应用 LibreOffice Writer 2 目标） |
