# M710 结果：非画布通用 GUI live 闭环任务套件 v1 **710-ok（5/5 任务达标；14/15 trials 成功；328.5s，0 训练/0 采集）**——冻结 M220 7,745 参数 UIA ranker（加载 66.3s）+ 通用反馈统一评分：Notepad++ Replace All 可逆 3/3、VLC Preferences 取消严格恢复 3/3、Firefox about:preferences 搜索恢复 2/3、Firefox about:addons 搜索恢复 3/3、VS Code Save As 取消严格恢复 3/3

> 日期：2026-12-29（M705/M706/M708 验证后统一可复现套件；预注册 `M710_PREREG.md`；桌面探测 OK；仅自己进程/temp profile/scratch 清理）
> 成本：0 训练/0 采集；live 总 328.5s（模型加载 66.3s）；各任务 3 trials。

## 1. 统一 scorecard（`experiments/computer_use/m710_noncanvas_live_suite_v1.py` → `results/computer_use/m710_noncanvas_live_suite.json`）
| 任务 | 成功 | 恢复核对 | 任务耗时 | 每 trial 秒 |
|---|---:|---|---:|---|
| **Notepad++ Replace All 可逆** | **3/3** | 前向磁盘 NEW=2/OLD=0 3/3；反向 disks equals_original 3/3（len 54） | 50.9s | 17.88 / 16.50 / 16.55 |
| **VLC Preferences 取消严格恢复** | **3/3** | dialog `简明偏好设置` 88 候选；Cancel selected 3/3；closed 3/3；pd_restore 0.00200/0.00094/0.00071；uia 0/0 | 23.4s | 8.97 / 7.26 / 7.19 |
| **Firefox about:preferences 搜索恢复** | **2/3** | trial1/2 pd_r 0.00269/0.00281、restored True（tracking 命中 4/3）；trial3 pd_r 0.00098 但动态 chrome 残差 added=10（Add Shortcut/Wikipedia/YouTube/Reddit/Add-ons/Expedia/Temu 右键项）>2 | 48.0s | 15.82 / 16.02 / 16.18 |
| **Firefox about:addons 搜索恢复** | **3/3** | pd_r 0.04484/0.04476/0.04315（<0.05）、removed 0、nav 不变、added 1/2/2（地址栏/Expedia 动态项） | 45.0s | 15.05 / 14.72 / 15.27 |
| **VS Code Save As 取消严格恢复** | **3/3** | 基线 UIA 稳定化 11/11/10 轮（base 75 候选）；Save As 3/3、Cancel selected 3/3；uia 0/0 3/3；pd_restore 0.00157/0.00327/0.00312；文件未变 3/3 | 94.7s | 30.84 / 31.86 / 31.99 |
| **合计** | **14/15** | 5/5 任务 ≥2/3 | 总 328.5s | — |
- 结论：① 非画布通用 GUI live 闭环套件 v1 以冻结 7,745 参数 UIA 排序器 + 通用反馈（UIA/像素/文件/窗口）达到 **5/5 任务达标、14/15 trial 成功**；② 覆盖 4 应用（Notepad++/VLC/Firefox/VS Code）与 5 类闭环（可逆文件编辑、对话框取消严格恢复、设置搜索恢复、插件页搜索恢复、异步 Electron 基线稳定化严格恢复）；③ Firefox prefs 唯一失败 (trial3) 为浏览器右键/地址栏动态 chrome 残差 added=10 超阈（视觉 pd_r 0.00098 已恢复、nav 不变、removed=0）——动态浏览器 UI 的恢复判定需区分页面视觉与 chrome 静态残差；④ 所有清理核对通过（仅自己进程/temp profile/scratch）。
- 诚实边界：live 评估用 UIA 候选结构，非 screenshot-only 像素策略；7.7k ranker 为冻结评估；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M711，0 训练；live 桌面 3 trials/任务；预注册）
- **菜单驱动多步 live 任务（测试 M220 ranker 菜单导航而非固定快捷键）**：
  1. **Notepad++ 菜单路径**：启动 scratch 文件（2×M711_OLD）→M220/find_cand 点 `Search` 菜单（UIA MenuItem）→捕获弹出菜单候选点 `Replace...` 打开 Replace 对话框→输入 M711_OLD→M711_NEW 点 Replace All→Ctrl+S 磁盘验证 NEW=2/OLD=0→反向恢复等于原文（同 M706 可逆闭环但入口改菜单点击）；3 trials。
  2. **VLC 菜单路径**：启动 VLC→M220 点菜单栏 `工具`/`Tools`（或 `视图`?）→弹出菜单点 `首选项`/`Preferences`→对话框 UIA→M220 Cancel→closed+严格恢复（pd<0.05、uia 0/0）；若菜单项不存在则记录失败诊断；3 trials。
  3. 判据 `711-ok` = 2/2 任务 ≥2/3 成功且恢复核对通过（或 partial 记录诊断）；0 训练/0 采集；仅自己进程/temp profile/scratch 清理。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M710：非画布 live 闭环套件 v1 **710-ok 5/5 任务、14/15 trials**（NPP 3/3、VLC prefs 3/3、FF prefs 2/3、FF addons 3/3、VSC Save As 3/3；328.5s 含模型加载 66.3s；0 训练/0 采集；下一步 M711 菜单驱动 NPP Search→Replace 与 VLC Tools→Preferences） |
