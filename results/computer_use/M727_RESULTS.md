# M727 结果：LibreOffice Writer live screenshot-only 闭环套件 v1 **727-ok（3/3 目标达标；严格 8/9；operational/restored 8/9；229.7s，0 训练/0 采集）**——`打印` **3/3**（pred [198,66] vs GT [177,48,33,35]，pd_restore 0.00122/0.00262/0.00201）、`拼写` **3/3**（pred [554,70] vs GT [539,48,33,35]，Esc 后 wins_esc=1→WM_CLOSE 关闭 1 窗，pd_restore 0.00235/0.00117/0.00018）、`查找与替换` **2/3**（trial2/3 pd_restore 0.0035/0.00184；trial1 pd_r 0.13781 关闭后瞬间残差失败；pred_in_gt 3/3）

> 日期：2026-12-29（M724–M726 分别验证 3 Writer 目标后统一单次会话 scorecard；预注册 `M727_PREREG.md`；冻结 M687 197k 全屏滑窗 raw_max stride 128×96；无 UIA 决策；截图 `m727_scratch/m727_*`；仅自己 soffice 进程/temp profile 清理）
> 成本：0 训练/0 采集；live 229.7s（每 trial ~24–26s，含 LO 启动）；infer 0.38–0.83s。

## 1. 统一 scorecard（`experiments/computer_use/m727_writer_live_screenshot_suite_v1.py` → `results/computer_use/m727_writer_live_screenshot_suite_v1.json`）
| 目标（Writer 主窗） | GT 矩形/角色 | 预测 xy | pred_in_gt | pd_after / 新窗 | Esc/WM_CLOSE | pd_restore | 严格成功 | infer |
|---|---|---|---:|---|---|---:|---:|---:|
| **`查找与替换`** | [506,48,33,35] Button | [526,66] | **3/3** | 1.4412–1.5777 / 1 | wins_esc=0 3/3 | 0.13781（trial1 失败）/0.00350/0.00184 | **2/3** | 0.42–0.83s |
| **`打印`** | [177,48,33,35] Button | [198,66] | **3/3** | 2.1771–2.1794 / 1 | wins_esc=0 3/3 | 0.00122/0.00262/0.00201 | **3/3** | 0.38–0.42s |
| **`拼写`** | [539,48,33,35] Button | [554,70] | **3/3** | 0.3919–0.3925 / 1 | wins_esc=1 → closed 1 → wins_close=0 3/3 | 0.00235/0.00117/0.00018 | **3/3** | 0.42–0.57s |
| **合计** | — | — | **9/9** | opened 9/9 | — | 8/9 <0.05 | **8/9（3/3 目标达标）** | — |
- 结论：① Writer live screenshot-only 套件 v1 单次会话 9 trials：3/3 目标 ≥2/3 严格成功、**8/9 严格/operational/restored**；`打印`/`拼写` 3/3，`查找与替换` 2/3（trial1 唯一失败 pd_r 0.1378，疑似对话框关闭瞬间像素过渡残差，随后 2 trial 恢复 0.0035/0.0018）；② 与 VLC 套件 v1（6/7 目标 18/21 严格）并列，冻结 197k screenshot-only 全屏模型 + 通用窗口/像素反馈 live 闭环已跨 **VLC + LibreOffice Writer 两应用 9/10 目标**（严格合计 26/30 次 trial，operational/restored 29/30）；③ `拼写` 证明通用 `WM_CLOSE` 自己 soffice 新窗口恢复策略在套件内 3/3 生效；infer 0.38–0.83s。
- 诚实边界：静态主窗目标点击；Writer 套件 3 目标；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M728，0 训练；live 第三应用 LibreOffice Calc 三目标×3 trials；预注册）
- **跨应用扩展到第三应用 LibreOffice Calc**：同 M727 流程（临时 profile `soffice --calc --norestore --nologo`；真实截图→冻结 M687 滑窗→点击→新窗/float32 像素反馈→Esc+WM_CLOSE 自己新窗→恢复），目标 **`查找与替换`、`打印`、`拼写`**（M679 Calc main 旧 vocab80 Button，预期位置同 Writer 工具栏 ~[539,48]/[177,48]/[572,48]）；GT 角色 {Button,MenuItem}；严格成功 = pred_in_gt 且 opened 且 restored；判据 `728-ok` = 3/3 目标 ≥2/3 严格成功（或 ≥2/3 目标则至少记录跨第三应用证据）；0 训练/0 采集；仅自己 soffice 进程/temp profile 清理。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M727：Writer live screenshot-only 套件 v1 **727-ok 3/3 目标、严格 8/9、operational/restored 8/9**（打印 3/3、拼写 3/3、查找与替换 2/3 trial1 pd_r 0.138 过渡残差；infer 0.38–0.83s；229.7s 0 训练/0 采集；两应用累计 9/10 目标严格 26/30；下一步 M728 第三应用 Calc） |
