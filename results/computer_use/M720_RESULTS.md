# M720 结果：float32 修复确认 live screenshot-only 闭环 **720-ok（2/3 目标严格达标：6/9 严格成功；operational 9/9；69.4s，0 训练/0 采集）**——`媒体(M) Alt+M` **3/3**（pred [38,38] vs GT [0,23,60,22]）、`视图(I) Alt+I` **3/3**（pred [366,34] vs GT [336,23,52,22]）；`帮助(H) Alt+H` **0/3**（pred [142,38] vs GT [388,23,57,22]）；opened 9/9（popup=1，pd_after 0.212/0.778/0.467）、restored 9/9（pd_restore 0.0401–0.0426 <0.05，popup_after_esc 0/9）

> 日期：2026-12-29（M719 后验发现 uint8 pixdiff 回绕 bug 后，float32 修复重跑确认；预注册 `M720_PREREG.md`；冻结 M687 197,360 参数全屏滑窗 raw_max stride 128×96；决策不用 UIA；截图保存于 `artifacts/computer_use/m5v/noncanvas_m672/m717_scratch/m720_*`）
> 成本：0 训练/0 采集；live 69.4s；桌面 OK；仅自己 VLC 进程清理；不改配置。

## 1. 结果（`experiments/computer_use/m720_live_screenshot_float32_confirm.py` → `results/computer_use/m720_live_screenshot_float32_confirm.json`）
| 目标 | pred_in_gt（严格） | opened/popup | pd_after | pd_restore | popup_after_esc | infer | 秒 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `帮助(H) Alt+H`（GT [388,23,57,22]） | 0/3（pred [142,38]） | 3/3 | 0.2121/0.2116/0.2121 | 0.04100/0.04063/0.04259 | 0/3 | 0.68/0.46/0.46 | ~7s |
| **`媒体(M) Alt+M`**（GT [0,23,60,22]） | **3/3**（pred [38,38]） | 3/3 | 0.7778/0.7777/0.7779 | 0.04089/0.04135/0.04018 | 0/3 | 0.45–0.46 | ~7s |
| **`视图(I) Alt+I`**（GT [336,23,52,22]） | **3/3**（pred [366,34]） | 3/3 | 0.4672/0.4670/0.4664 | 0.04060/0.04047/0.04014 | 0/3 | 0.46 | ~7s |
| **合计** | **6/9（Media/View 2/3 目标达标）** | **9/9** | — | **0.0401–0.0426 (<0.05)** | **0/9** | 0.45–0.68s | 69.4s |
- 结论：**live screenshot-only 闭环成立（2/3 目标严格达标）**：冻结 M687（197,360 参数、无 UIA 候选输入）对 VLC 主窗真实截图的 3 个菜单目标，`媒体`/`视图` 各 3/3 预测点击落入目标菜单项，点击后 popup 9/9 打开、通用像素反馈 pd_after>0.2、Esc+鼠标中性后 pd_restore≈0.041 <0.05 且无 popup → restored 9/9；operational_complete 9/9。`帮助` 目标 0/3 预测 [142,38]（落在邻近 音频/视频 菜单区域）为模型视觉混淆边界（与 M715 VLC 8/9 一致：帮助是唯一 miss）。
- 诚实边界：仅 VLC 菜单栏 3 目标、静态截图滑窗 0.45–0.68s/次；restored 残差 ~0.041 接近 0.05 阈值（VLC 微渲染/焦点差异），已记录；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M721，0 训练；live 3 新目标×3 trials；预注册）
- **live screenshot-only 闭环在更多 VLC 菜单目标上复现**：同 M720 流程/修复（float32 pixdiff、保存截图），换 3 个新目标 **`工具(S) Alt+S`、`播放(L) Alt+L`、`播放列表`** 各 3 trials；验证冻结 M687 screenshot-only 闭环成功是否可重复跨目标（判据 `721-ok` = ≥2/3 目标 ≥2/3 严格成功）；同时若某目标失败记录预测 xy vs GT；0 训练/0 采集；仅自己 VLC 进程。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M720：float32 修复确认 live screenshot-only 闭环 **720-ok 2/3 目标达标**（严格 6/9：媒体 3/3、视图 3/3、帮助 0/3；operational 9/9 popup=1；restored 9/9 pd_restore 0.0401–0.0426 <0.05 popup_after_esc 0；69.4s 0 训练/0 采集；下一步 M721 新 3 目标复现） |
