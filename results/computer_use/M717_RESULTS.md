# M717 结果：live screenshot-only 闭环试点（VLC 主窗 `帮助(H) Alt+H`） **partial（0/3，17.3s，0 训练/0 采集）**——代码 bug：`M247.pixdiff` 需 numpy 数组但传入 PIL Image（`'Image' has no attribute 'shape'`）在点击前抛错，闭环中断；推理已跑完 3/3：预测 `[142,38]`/`[202,38]`/`[142,38]` vs UIA GT `[388,23,57,22]`（0/3 落在目标菜单项区域；推理 0.45–0.70s/次）

> 日期：2026-12-29（M716 全屏消融后首次 live screenshot-only 点击试点；预注册 `M717_PREREG.md`；冻结 M687 197,360 参数全屏滑窗 raw_max stride 128×96；决策不用 UIA 候选；仅自己 VLC 进程清理）
> 成本：0 训练/0 采集；live 17.3s；桌面 OK（2560×1440）。

## 1. 结果（`experiments/computer_use/m717_live_screenshot_only_vlc_help.py` → `results/computer_use/m717_live_screenshot_only_vlc_help.json`）
| Trial | 模型预测 xy | UIA GT rect（仅分析） | pred_in_gt | infer | 错误 |
|---|---|---|---:|---:|---|
| 1 | [142.0, 38.0] | [388,23,57,22]（帮助） | False | 0.70s | AttributeError: 'Image' object has no attribute 'shape'（pixdiff 入参应为 np 数组） |
| 2 | [202.0, 38.0] | 同上 | False | 0.48s | 同上 |
| 3 | [142.0, 38.0] | 同上 | False | 0.45s | 同上 |
- 诊断：① `M247.pixdiff(after_shot, base_shot)` 传入 PIL Image 导致在点击前异常（未实际点击/未做 Esc 恢复/未测反馈）；修复：传入 `np.asarray(shot)` 或使用 `M673.stable_shot` 返回数组；② 预测本身 0/3 落在 `帮助` 菜单项：模型把峰值放在 x=142/202, y=38（其他菜单项/邻近位置），且 3 次预测不稳定（142 vs 202），说明 live 截图上目标词响应受屏幕状态/光标/背景细微差异影响；需进一步验证是单目标特例还是多目标普遍现象，并保存 live 截图分析。
- 诚实边界：partial 0/3；未得到真实点击-反馈闭环结果；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 下一步（M718，0 训练；live 桌面 3 trials；预注册修正）
- **M717 修复 + 多目标 live screenshot-only 闭环试点**：修复 pixdiff 入参（np.asarray），保存每次真实截图到 `artifacts/.../m717_scratch/`；在 VLC 主窗上对 **3 个旧 vocab80 菜单目标** `帮助(H) Alt+H`、`媒体(M) Alt+M`、`视图(I) Alt+I` 各 3 trials：冻结 M687 全屏滑窗（512×288 stride 128×96 raw_max）预测点击→pyautogui 点击→通用反馈（新 popup 窗口 Qt5QWindowPopup* 或像素 pd_after>0.01）→Esc→恢复核对（无 popup + pd_restore<0.05）；记录 pred/GT/pred_in_gt/infer/pd/feedback/restored；判据 `718-ok` = ≥2/3 目标 ≥2/3 成功（若整体点击定位/闭环失败则记录 screenshot-only live 边界并转下一步）；0 训练/0 采集；仅自己 VLC 进程。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M717：live screenshot-only VLC 帮助菜单试点 **partial 0/3**（像素 diff 入参 PIL bug 中断闭环；推理 3/3 预测 [142/202,38] 未落入帮助 GT [388,23,57,22]；infer 0.45–0.70s；17.3s 0 训练/0 采集；下一步 M718 修复+3 目标×3 trials） |
