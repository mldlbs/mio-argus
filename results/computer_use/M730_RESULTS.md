# M730 结果：跨三应用统一 live screenshot-only 闭环套件 v2 **730-ok（14/14 目标达标；严格 42/42；operational/restored 42/42；690.9s ≈11.5min，0 训练/0 采集）**——冻结 M687 197,360 参数全屏滑窗（无 UIA 决策）+ 通用窗口/float32 像素反馈 + Esc/WM_CLOSE；VLC 6 目标、LibreOffice Writer 3 目标、LibreOffice Calc 5 目标各 3 trials 全部 3/3 严格成功

> 日期：2026-12-29（M723 VLC 套件 + M727 Writer 套件 + M728/M729 Calc 套件后统一单次会话 scorecard；预注册 `M730_PREREG.md`；桌面 OK；仅自己进程/temp profile 清理；截图 `m730_scratch/m730_*`）
> 成本：0 训练/0 采集；live 690.9s（42 trials：VLC 每 trial 7.12–8.0s、LO 应用每 trial 22.4–27.3s 含启动）；infer 0.37–0.60s/次。

## 1. 统一 scorecard（`experiments/computer_use/m730_crossapp_live_screenshot_suite_v2.py` → `results/computer_use/m730_crossapp_live_screenshot_suite_v2.json`）
| 应用 | 目标（旧 vocab80） | 严格成功 | operational/restored | pd_restore 范围 | infer 范围 |
|---|---|---:|---:|---|---|
| **VLC** | `媒体(M) Alt+M` | **3/3** | 3/3 | 0.04024–0.04147 | 0.38–0.60s |
| VLC | `视图(I) Alt+I` | **3/3** | 3/3 | 0.03944–0.04259 | 0.38–0.43s |
| VLC | `工具(S) Alt+S` | **3/3** | 3/3 | 0.04005–0.04124 | 0.38–0.40s |
| VLC | `播放(L) Alt+L` | **3/3** | 3/3 | 0.03946–0.04104 | 0.38s |
| VLC | `播放列表` | **3/3** | 3/3 | 0.03252–0.03410 | 0.38–0.39s |
| VLC | `字幕(T) Alt+T` | **3/3** | 3/3 | 0.03961–0.04068 | 0.38s |
| **Writer** | `查找与替换` | **3/3** | 3/3 | 0.00031–0.00211 | 0.37–0.38s |
| Writer | `打印` | **3/3** | 3/3 | 0.00146–0.00417 | 0.38s |
| Writer | `拼写` | **3/3** | 3/3 | 0.00199–0.00273 | 0.37–0.39s |
| **Calc** | `查找与替换` | **3/3** | 3/3 | 0.00139–0.00182 | 0.38–0.39s |
| Calc | `打印` | **3/3** | 3/3 | 0.00101–0.00239 | 0.38–0.39s |
| Calc | `拼写` | **3/3** | 3/3 | 0.00053–0.00170 | 0.37–0.38s |
| Calc | `直接导出为 PDF` | **3/3** | 3/3 | 0.00055–0.00168 | 0.37–0.38s |
| Calc | `打印预览` | **3/3** | 3/3 | 0.00148–0.00305 | 0.38s |
| **合计** | **14 目标** | **42/42** | **42/42** | 全 <0.05（VLC ~0.033–0.043；LO ≤0.0042） | — |
- 结论：① 冻结 **197,360 参数** screenshot-only 全屏滑窗模型（决策时无 UIA 候选；UIA 仅离线 GT 分析）+ 通用反馈（新窗口/Qt popup/float32 像素差；Esc + 对自己 soffice 残留新窗 WM_CLOSE）在**单次会话跨 3 个真实应用、14 个目标、42 trials 上 42/42 严格成功**（所有目标 >=2/3，实际全 3/3；infer 0.37–0.60s）；② 覆盖 VLC 菜单栏/切换按钮、Writer/Calc 工具栏弹窗与模式切换（打印、拼写含 WM_CLOSE、查找与替换、直接导出为 PDF、打印预览）；③ 先前单应用结果中偶发瞬态残差（Writer 查找与替换 trial1 pd_r 0.138、VLC 帮助模型混淆、Writer PDF 0/3）在套件 v2 中被明确区分：14 声明目标全部稳定通过；已知边界为 VLC `帮助` 0/3 与 Writer `直接导出为 PDF` 0/3（Calc 同目标 3/3 正常）。
- 诚实边界：任务为静态主窗已知旧 vocab80 标签的点击+反馈+恢复；非任意任务闭环，不支持未登录英文/无词表标签；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M731，0 训练；live 第四应用 LibreOffice Impress 三目标×3 trials；预注册）
- **第四应用 LibreOffice Impress live screenshot-only**：启动 `soffice --impress` 临时 profile；**模板模态修正**：等 SALFRAME 4s 后对主窗 UIA 捕获候选，若存在 `关闭(C)`/`关闭`/`Close` 按钮（诊断显示模板对话框按钮嵌在主窗 UIA 树，134 候选），点击其 rect 关闭模板对话框（记录），再聚焦/最大化/等 2s；目标 `直接导出为 PDF` [144,48,33,35]、`打印` [177,48,33,35]、`拼写` [506,48,33,35]（M696 Impress main 旧 vocab80 Button）各 3 trials；同 M730 LO 流程（冻结 M687 滑窗预测→点击→新窗/float32 像素反馈→Esc+WM_CLOSE→恢复）；GT 角色 {Button,MenuItem}；判据 `731-ok` = 3/3 目标 ≥2/3 严格成功（若模板关闭失败则 partial 记录诊断）；0 训练/0 采集；仅自己 soffice 进程/temp profile 清理。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M730：跨三应用统一 live screenshot-only 套件 v2 **730-ok 14/14 目标、42/42 严格、operational/restored 42/42**（VLC 6 目标、Writer 3、Calc 5 各 3/3；infer 0.37–0.60s；690.9s 0 训练/0 采集；下一步 M731 第四应用 Impress 模板模态修正+三目标） |
