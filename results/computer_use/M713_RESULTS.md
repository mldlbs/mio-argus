# M713 结果：非画布通用 GUI live 闭环任务套件 v2 **713-ok（7/7 任务达标；19/21 trials 成功；360.4s，含模型加载 42.0s，0 训练/0 采集）**——冻结 M220 7,745 参数 UIA ranker + 通用反馈，7 任务×3 trials（键盘+菜单两入口）统一 scorecard：4 任务 3/3、3 任务 2/3

> 日期：2026-12-29（M710 套件 v1 5/5 14/15；M711/M712 菜单驱动 2/2；本步统一可复现套件 v2；预注册 `M713_PREREG.md`；桌面 OK；仅自己进程/temp profile/scratch 清理；VLC 只 Cancel 未改配置）
> 成本：0 训练/0 采集；live 360.4s（模型加载 42.0s；7 任务耗时 48.2/62.0/20.4/24.1/43.1/42.7/77.9s）。

## 1. 统一 scorecard（`experiments/computer_use/m713_noncanvas_live_suite_v2.py` → `results/computer_use/m713_noncanvas_live_suite_v2.json`）
| 任务 | 成功 | 恢复核对 | 耗时 | 每 trial 秒 |
|---|---:|---|---:|---|
| **NPP Replace All 键盘入口（可逆）** | **3/3** | 磁盘 NEW=2/OLD=0 3/3；反向 equals_original 3/3 | 48.2s | 16.10 / 16.06 / 16.01 |
| **NPP 菜单 Search→Replace（可逆）** | **3/3** | 菜单点击+对话框+磁盘 NEW=2/OLD=0、反向 equals_original 3/3 | 62.0s | 20.65 / 20.70 / 20.67 |
| **VLC Preferences 键盘 Ctrl+P 取消** | **3/3** | 对话框 `简明偏好设置` 88 候选；Cancel selected 3/3；closed 3/3；pd_restore 0.00193/0.00042/0.00025；uia 0/0 | 20.4s | 6.81 / 6.77 / 6.84 |
| **VLC 菜单 工具→偏好设置(P)→取消** | **3/3** | 菜单/弹出项/对话框/Cancel selected 3/3；closed 3/3；pd_restore 0.03261/0.03259/0.03246；uia 0/0 | 24.1s | 8.03 / 8.03 / 8.02 |
| **Firefox about:preferences 搜索恢复** | **2/3** | trial2/3 pd_r 0.00263/0.00221、tracking 命中 3、nav 不变、removed 0、added 1（地址栏）；trial1 pd_r 0.3693 失败（页面晚期变化） | 43.1s | 14.84 / 14.10 / 14.16 |
| **Firefox about:addons 搜索恢复** | **3/3** | pd_r 0.04361/0.04480/0.04429（<0.05）、removed 0、nav 不变、added 1/2/2（地址栏/Expedia 动态） | 42.7s | 14.17 / 14.27 / 14.21 |
| **VS Code Save As 取消严格恢复** | **2/3** | trial2/3 基线稳定化 10/9 轮（base 75 候选），uia 0/0，pd 2e-05/0.00178，文件未变；trial1 base 稳定化仅 6 轮（base 73 候选，少 `Remote Connections: Off`/`Spaces: 4` 等异步项）→ 恢复后 uia 10/8 残差、pd 0.01194 失败 | 77.9s | 22.41 / 28.27 / 27.23 |
| **合计** | **19/21** | 7/7 任务 ≥2/3 达标 | 总 360.4s | — |
- 结论：① 套件 v2 覆盖 4 应用/7 任务族/键盘+菜单入口，达到 **7/7 任务 ≥2/3、19/21 trial 成功**，冻结 M220 7,745 参数 ranker 候选选择与通用反馈闭环稳定；② 失败 2 例均为动态 UI 时序/残差：Firefox prefs trial1 页面晚期变化（pd 0.369），VS Code trial1 基线稳定化仅 6 轮（Electron 异步项未全加载，base 73 vs 75）；③ 全部清理核对通过（仅自己进程/temp profile/scratch；VLC 未改配置）。
- 诚实边界：live 评估用 UIA 候选结构，非 screenshot-only 像素策略；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M714，blocking-instrument；0 训练/0 采集）
- **冻结 crop 模型对 M696 新截图的零样本泛化评估**（M687/M698/M702 均未见过 M696 截图；判断“真实数据扩充/新状态”价值与诚实泛化边界）：
  - 数据：M696 的 20 张新截图，旧 vocab80 匹配 140 标注（Impress 62/Draw 57/VLC 9/SumatraPDF 6/NPP 5/Obsidian 1）；每标注 3 裁剪（RandomState(714) 固定，裁剪框在标注周围 512×288）→ 420 裁剪；标注按 app 分：未见应用（Impress/Draw/Obsidian）、holdout 新状态（SumatraPDF 3 新状态 6 标注）、已见应用新状态（VLC 9/NPP 5）。
  - 模型：冻结 M687（VL 80, 77 屏 1876 train）、M698（97 屏 2009 train）、M702（dedup 1616 train）checkpoint，top1-in-box 总体/按 app/按状态/唯一 vs 重复标注拆分；对比各自训练集内 legacy holdout（M687 12.61% 等）。
  - 输出 JSON/MD；0 训练/0 采集；不宣称 10¹⁰。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M713：非画布 live 闭环套件 v2 **713-ok 7/7 任务、19/21 trials**（NPP 键盘 3/3 + 菜单 3/3；VLC 键盘 3/3 + 菜单 3/3；FF prefs 2/3；FF addons 3/3；VSC Save As 2/3；360.4s 含模型加载 42.0s；0 训练/0 采集；下一步 M714 冻结模型 M696 新屏零样本泛化评估） |
