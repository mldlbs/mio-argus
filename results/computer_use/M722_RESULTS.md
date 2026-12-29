# M722 结果：live screenshot-only 闭环 `播放列表`（GT 角色修正）+ 新目标 `字幕(T) Alt+T` **722-ok（2/2 目标严格达标，6/6 严格，46.8s，0 训练/0 采集）**——`播放列表`（GT 角色 Button，矩形 [0,49,62,22]）pred [30,62] **3/3**（pd_after 0.037，popup=0 toggle，restored pd_restore 0.033–0.034）；`字幕(T) Alt+T`（MenuItem，[226,23,55,22]）pred [258,38] **3/3**（pd_after 0.098，popup=1，pd_restore 0.0401–0.0409）

> 日期：2026-12-29（M721 后修正 GT 角色并新增字幕目标；预注册 `M722_PREREG.md`；冻结 M687 197,360 参数全屏滑窗 raw_max stride 128×96；决策不用 UIA；截图保存 `m722_*`）
> 成本：0 训练/0 采集；live 46.8s；桌面 OK；仅自己 VLC 进程清理。

## 1. 结果（`experiments/computer_use/m722_screenshot_playlist_subtitle.py` → `results/computer_use/m722_screenshot_playlist_subtitle.json`）
| 目标 | GT 矩形/角色 | 预测 xy | pred_in_gt | pd_after / popup | pd_restore | 严格成功 | infer |
|---|---|---|---:|---|---:|---:|---:|
| **`播放列表`**（Button toggle） | [0,49,62,22] Button | [30,62] | **3/3** | 0.03707/0.03697/0.03685；popup=0 | 0.03300/0.03403/0.03333 | **3/3** | 0.73/0.47/0.47s |
| **`字幕(T) Alt+T`** | [226,23,55,22] MenuItem | [258,38] | **3/3** | 0.09825/0.09811/0.09793；popup=1 3/3 | 0.04007/0.04092/0.04059 | **3/3** | 0.45/0.47/0.47s |
| **合计** | — | — | **6/6** | operational 6/6 | 全 <0.05 | **6/6（2/2 目标达标）** | — |
- 结论：① `播放列表` 角色修正后 pred_in_gt 3/3、严格成功 3/3（toggle 按钮无 popup，像素变化 pd_after≈0.037>0.01 判定操作、Esc+鼠标中性后 pd_restore≈0.033<0.05）；② 新目标 `字幕(T) Alt+T` 3/3 严格成功（预测 [258,38] 在 GT [226,23,55,22] 内、popup 打开、恢复）；③ 累计 live screenshot-only VLC 主窗 7 个目标中：媒体/视图/工具/播放/播放列表/字幕 各 3/3 严格（18/18），帮助 0/3（模型邻近区域混淆）→ **6/7 目标、18/21 严格成功；operational/restored 全部 24/24**（跨 M720/721/722），冻结 197k 全屏模型+通用 popup/像素反馈闭环成立（无 UIA 候选决策）。
- 诚实边界：仅 VLC 单应用主窗静态截图；infer 0.45–0.73s；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M723，0 训练；live 桌面；预注册）
- **live screenshot-only VLC 闭环套件 v1（7 目标×3 trials 统一 scorecard）**：合并 7 个已验证/评估过的旧 vocab80 目标 `帮助(H) Alt+H`、`媒体(M) Alt+M`、`视图(I) Alt+I`、`工具(S) Alt+S`、`播放(L) Alt+L`、`播放列表`、`字幕(T) Alt+T` 各 3 trials，统一流程（冻结 M687 197k 全屏滑窗 raw_max stride 128×96，无 UIA 候选；float32 pixdiff；Esc+鼠标中性恢复；GT 角色 {MenuItem,Button}）；输出统一 scorecard `m723_screenshot_live_suite_v1.json`（每目标 strict/operational/restored、pd_after/pd_restore、infer、pred_in_gt、总严格/operational/restored、每 trial 秒）；判据 `723-ok` = ≥6/7 目标 ≥2/3 严格成功 + JSON/MD + check_status_numbers；0 训练/0 采集；仅自己 VLC 进程。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M722：live screenshot-only `播放列表` 角色修正+`字幕` **722-ok 6/6 严格（2/2 目标）**（播放列表 pred [30,62] in Button [0,49,62,22] 3/3 pd_after 0.037 restored 0.033；字幕 pred [258,38] in [226,23,55,22] 3/3 popup=1 restored 0.040；infer 0.45–0.73s；46.8s 0 训练/0 采集；累计 6/7 目标 18/21 严格；下一步 M723 七目标统一 live 套件 v1） |
