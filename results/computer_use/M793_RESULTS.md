# M793 结果：NPP 5-step 可逆菜单序列 + Replace All 可逆多步磁盘闭环组合链 guarded live（同一 own NPP/文档，冻结 M765 recipe v2）**`793-ok`（canonical 首次通过；3/3 trials 组合链成功；菜单 3/3 trials 5/5 steps strict、聚合 step strict 15/15、restored 15/15、pred_in_client 15/15；Replace All 6/6 in_gt、UIA 回读 12/12 字段==token、正向/反向/after-kill 磁盘 exact 3/3；clipboard 未使用/未记录；guard0/nonown0/errors[]；0 训练/0 采集；1 live 会话 134.0s）**

> 日期：2026-12-31（M792 预注册后，状态 next_action=M793；运行开始 14:39:09 距 last_run 2026-12-31T14:10:53 = 28m16s ≥20min；桌面探测 OK 2560×1440；运行前无已有用户 Notepad++ 进程 `npp_procs []`；py_compile + `--dry-run` 通过后按 `M792_PREREG.md` §2 执行；0 训练/0 采集）
> 成本：**1 live 会话**（134.0s ≈2.23min）；0 训练/0 采集；今日 2026-12-31 预算：train_runs_today=4 / train_minutes_today=11.17（cap600）、collect_sessions_today=4（cap unlimited）、live_sessions_today 9→10。
> 证据：`experiments/computer_use/m793_npp_5step_replaceall_chain_guarded.py` → `results/computer_use/m793_npp_5step_replaceall_chain_guarded.json`；截图 `artifacts/computer_use/m5v/noncanvas_m672/m793_scratch/`（57 PNG：每 trial 菜单 base/after/restore + Replace dialog/after 等）；预注册 `results/paper/M792_PREREG.md`；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`（759,781 bytes，未改动，冻结）。

## 1. 模型/会话/协议
- **模型**：单冻结 M765 recipe v2 checkpoint `policy_gui_ground_m765_npp_v2.pt`（V_task=12，`GuiGroundV5(12)`=188,588 params≤10⁸；split=fresh；**0 训练/不微调**）；旧 vocab80/旧 checkpoint/M758 等未改。
- **应用/会话**：仅 own Notepad++ `-multiInst -nosession` + own scratch ASCII `m793_live_doc.txt`（3 行 CRLF：`M770_OLD alpha`/`M770_OLD beta`/`keep M770 tail`；2×`M770_OLD`；len47；orig sha256 `7f39230c...`；每 trial 重建/删除；无用户数据）；启动前无已有用户 NPP；own 最大化/前台；每 trial own kill_tree/temp 删除；非 own 新窗严格 guard0/nonown0/errors[]；clipboard 未使用/未记录（used_any=false，content_never_logged=true）；不触碰 explorer/GIMP/QGIS/用户文件/凭据/系统设置。
- **每 trial 同一 own NPP/文档顺序执行**：
  - **Part 1：5-step 可逆菜单序列（纯 screenshot-only；同 M788 协议）**：`File → Edit → Search → View → Settings`；每 step 基线双截图稳定门（base_stability_tries 全 1）→ sliding raw_max mask [2,0,2558,1390] 预测目标菜单（GT File[0,23,33,19]/Edit[33,23,36,19]/Search[69,23,53,19]/View[122,23,41,19]/Settings[302,23,60,19]；pred 全 in GT/client 才点击）→ 点击 → 1.2s 验证菜单打开（全 15/15）→ Esc → restore 循环≤3（restore_attempts 全 1；pd_restore 0.00208–0.00559 <0.05）→ 下一步；每 trial 72 actions。
  - **Part 2：Replace All 可逆多步磁盘闭环（同 M773 v2/M779 协议）**：Ctrl+H 打开 own Replace 对话框（#32770）→ 截图 → screenshot-only 预测 Find what:/Replace with:/Replace All（pred Find what [1102,614] 正向/[1158,614] 反向；Replace with [1102,642]/[1162,642]；Replace All [1494,674] in GT [1419,660,137,23]，全部 in_gt）→ 输入策略 A **UIA Edit `set_edit_text`+回读==token**（策略 B 剪贴板 fallback 未触发；策略 C 未触发；12/12 字段 readback_ok=true 且 ==目标 token）→ 点击预测 Replace All → 1.0s → own 消息框未检测（message_box detected=false；正常，同 M706/M779）→ 关闭对话框 → Ctrl+S → 读磁盘验证 **正向 exact expected_forward**（NEW=2/OLD=0，len47，sha `9e78d289421ca66cafb3ea57ee3ef2be74f5a1230313c4f39086477cf50e16c8`）→ 反向 phase Find=`M770_NEW`/Replace=`M770_OLD` → 回读 gate → Replace All → Ctrl+S → 读磁盘验证 **反向 exact original**（OLD=2/NEW=0，bytes/sha256 `7f39230cb07aeee571bf0722b10640836fd80130526c63ebbea73dfc0afa57b1` 逐字节相等）→ own kill_tree → **after-kill 磁盘验证 exact original**（3/3）→ temp 删除。

## 2. 结果（`m793_npp_5step_replaceall_chain_guarded.json`）
| 指标 | 结果 | 判据/说明 |
|---|---:|---|
| trials | **3**（每 trial 72 actions、43.61 / 43.42 / 43.67s；cleanup_trial=true） | 1 live 会话 134.0s |
| **组合链成功 trials** | **3/3**（菜单 3/3 strict AND Replace All 正/反/after-kill exact） | ≥2/3 PASS |
| 菜单 step strict | **15/15**（File/Edit/Search/View/Settings 各 3/3；pred File[18,34]/Edit[50,38]/Search[102,34]/View[146,38]/Settings[330,34] 一致且 in GT/client；rank1/margin0） | ≥14/15 PASS |
| 菜单 restored | **15/15**（restore_attempts 全 1；pd_restore 0.00208–0.00559） | 15/15 PASS |
| 菜单 pred_in_client | **15/15** | 15/15 PASS |
| 菜单 menu_opened | **15/15**（pd_after 验证通过；日志 menu=True 全） | 报告 |
| Replace All 预测 in_gt | **6/6**（正/反向 3+3；pred [1494,674] in GT [1419,660,137,23]） | 6/6 PASS |
| Find what: / Replace with: 预测 | **6/6 / 6/6 in_gt**（pred 正向 Find[1102,614]/Replace[1102,642]，反向 Find[1158,614]/Replace[1162,642]） | 输入定位 |
| 输入回读 gate | **12/12 字段 readback_ok=true 且 ==目标 token**（全 `uia:set_edit_text`；正向 M770_OLD→M770_NEW；反向 M770_NEW→M770_OLD） | PASS |
| 正向磁盘 exact expected_forward | **3/3**（NEW=2/OLD=0，len47，sha `9e78d289421ca66cafb3ea57ee3ef2be74f5a1230313c4f39086477cf50e16c8`） | 3/3 PASS |
| 反向磁盘 exact original | **3/3**（OLD=2/NEW=0，len47，sha `7f39230cb07aeee571bf0722b10640836fd80130526c63ebbea73dfc0afa57b1` 逐字节相等） | 3/3 PASS |
| after-kill 磁盘 | **3/3 equals_original**（sha 同 `7f39230c...`） | 3/3 PASS |
| clipboard | used_any=false、all_restored=true、left_own_token_any=false、content_never_logged=true | PASS |
| infer | 0.37–0.57s | 仅报告，不做 1/100 延迟主张 |
| cleanup/guard | launched pids [15572,39136,25308] alive=[]；npp_processes_after=[]；temp_txt_left=[]；global_nonown_new=[]；guard_violations=0；nonown_new_windows_total=0；errors=[]；cleanup_ok=true；57 scratch PNG；temp doc 删除；无可见 NPP | 全部通过 |
| **判定** | **`793-ok`**（criteria 全 true） | 组合链 live 证据成立 |

- 对比 M779（3-step 菜单 + Replace All 组合链 3/3，103.6s）：本次菜单序列 3-step→**5-step（+Edit/Search）**，组合链更长（15 menu sequential steps + 6 Replace phases；每 trial 72 actions），仍全 strict/磁盘 exact；冻结单模型 188,588 params 不变；纯 screenshot-only 菜单 + UIA 回读 Replace All 输入（诚实边界）。

## 3. 诚实边界
- **NPP 仍第 7 个开源 app in-domain 专家路线（非 held-out 泛化证明）**；本任务仅指定组合链（5-step 可逆菜单序列 + Replace All 可逆多步磁盘闭环），不覆盖全部 NPP 控件/通用 GUI；离线弱项 Tools 52.5%、Find Next 0/4、Close 0/4 仍在；重复已验证能力（M788 5-step + M773/M779 Replace All）但形成更长菜单链/多反馈（disk semantic）多任务链。
- 菜单部分纯 screenshot-only 选点；Replace All 输入/回读使用 UIA `set_edit_text`+回读（非纯截图端到端）；未能独立验证键盘/IME 输入纯截图路径边界保留。
- Firefox 路线已关闭（M783 v1 49/84、M786 v2 56/84、M791 ensemble 62/84 均 <80%；无 Firefox live；检查点/JSON 保留为诚实负结果资产；Firefox 未加入主 app 计数、degraded 无 about:addons）。
- M758 6 应用 23 目标、M767/M768 7 应用 28 目标、M771 partial、M773 773-ok、M776 776-ok/attempt1 partial、M779 779-ok/attempt1 partial、M780 v3.4、M782/M783/M785/M786/M788/M791/v3.5 结果与边界原样保留；10¹⁰ 本地无权重/离线 parity 未测 boundary 不变；广义 H' 未证明；screenshot-only 通用 GUI 未解；infer 仅报告不做 1/100 live 延迟主张；M793 未对 Qwen 重跑对照（8B≠10¹⁰）；0 训练/0 采集。
- 预算：今日 2026-12-31 train_runs_today=4、train_minutes_today=11.17（cap600）、collect_sessions_today=4（cap unlimited）、live_sessions_today=10（M793 第 10 次 live）。

## 4. 下一步（M794：capstone v3.6 addendum 文档收口；docs/offline only；0 训练/0 采集/0 live）
- 更新 `results/paper/H_PRIME_CAPSTONE_20261230.md` 为 v3.6（标题/范围/日期块 + 顶部 `## v3.6 Addendum`；保留 v3.5/v3.4/v3.3/v3.2/v3.1 正文）：汇总 M790–M793（Firefox 双冻结等权热图集成离线 partial 62/84=73.81%，v1 49/84→v2 56/84→ens 62/84，chrome 62/65=95.38%，Help 1/12 瓶颈，按预注册关闭 Firefox 路线/负结果资产保留；回退 NPP 组合链扩展 M792 预注册 + M793 **793-ok** 3/3 trials 组合链、5-step 菜单 15/15 strict/restored/pred_in_client、Replace All 6/6 in_gt、UIA 回读 12/12、正/反/after-kill 磁盘 exact 3/3、clipboard 未使用、134.0s、0 训练/0 采集）；边界全部保留；更新 GOAL v3.216/report v3.243/M486/state v1060；之后按 §9.1 继续评估下一 lever。

## 5. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-31 | v1.0 | M793 NPP 5-step 可逆菜单序列 + Replace All 可逆多步磁盘闭环组合链 guarded live **`793-ok`（canonical 首次通过；0 训练/0 采集；1 live 134.0s）**：单冻结 M765 recipe v2 188,588 params V_task=12；own NPP -multiInst -nosession + own scratch ASCII m793_live_doc.txt（3 行 CRLF 2×M770_OLD len47 sha 7f39230c...；每 trial 重建/删除）；每 trial 72 actions（43.61/43.42/43.67s）；组合链 3/3；菜单 3/3 trials 5/5 steps strict（File[18,34]/Edit[50,38]/Search[102,34]/View[146,38]/Settings[330,34]）、step strict 15/15、restored 15/15（attempts 全 1；pd_restore 0.00208–0.00559）、pred_in_client 15/15、menu_opened 15/15；Replace All 6/6 in_gt（pred [1494,674] in GT [1419,660,137,23]）；Find what/Replace with 各 6/6 in_gt；UIA set_edit_text+回读 12/12 字段==token；clipboard 未使用/未记录；正向 exact expected_forward NEW=2/OLD=0 sha 9e78d289 3/3；反向 exact original 7f39230c 3/3；after-kill exact 3/3；infer 0.37–0.57s 仅报告；cleanup/guard0/nonown0/errors[]（pids [15572,39136,25308] killed、temp removed、无可见 NPP、57 PNG）；边界 NPP in-domain 非 held-out/仅指定组合链不覆盖全部控件/通用 GUI、菜单纯 screenshot-only/Replace UIA 输入非纯截图端到端、Firefox 路线关闭负结果资产保留、M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/v3.4/v3.5/10¹⁰ 离线边界不变、无通用 GUI/1/100 主张、未重跑 Qwen；预算今日 train 4/11.17min collect 4 live 10；下一步 M794 capstone v3.6 addendum 文档收口（0/0/0） |
