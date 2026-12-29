# M717 预注册（live screenshot-only 闭环试点：VLC 主窗真截图 → 冻结 M687 全屏滑窗预测 `帮助(H) Alt+H` 点击 → 通用像素/popup 反馈 → Esc 恢复；0 训练；3 trials）

> 日期：2026-12-29（M716：M687 全屏滑窗在 M696 新屏零样本 53.57%、VLC main 8/9；本步首次把 screenshot-only 冻结模型预测接到真实桌面点击闭环，决策时不用 UIA 候选）
> - `experiments/computer_use/m717_live_screenshot_only_vlc_help.py`（0 训练/0 采集；桌面探测失败 abort；仅自己启动 VLC 进程清理；不改配置）：
>   1. 启动 `vlc.exe --no-video --no-playlist-autostart`，聚焦/最大化，等 1.5s；抓真实全屏 2560×1440 截图作为 baseline（同时抓一次主窗 UIA 仅用于记录目标菜单项 GT 矩形做离线分析，不参与预测）。
>   2. **screenshot-only 预测**：加载冻结 M687 `GuiGroundV5`（197,360 参数，vocab80）；对目标词 `帮助(H) Alt+H` 在全屏上滑窗 512×288 stride 128×96（221 窗，batch 64 GPU），目标词通道 logits 映射 640×360（4px cell）取 max，全局 argmax cell 中心 → 预测点击 (px,py)；记录 infer 秒。
>   3. 点击 (px,py)；等 1.0s；**通用反馈**：检测 VLC pid 新可见 popup 窗口（class 含 Qt5QWindowPopup）或像素 pd_after>0.01 判定菜单打开；记录 pd_after、popup 信息、pred 是否落在 UIA GT 矩形（仅分析）。
>   4. Esc 关闭；等 0.8s；验证无 popup 且 pd_restore<0.05 → restored；success = menu_opened_feedback 且 restored；3 trials；记录 pred/infer_seconds/pd/restored/trial_seconds。
>   5. 输出 `results/computer_use/m717_live_screenshot_only_vlc_help.json` + MD；判据 `717-ok` = ≥2/3 trial 成功；0 训练/0 采集；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 1. 边界
- 仅 live 评估（0 训练/0 采集）；仅自己启动 VLC；不触碰 explorer/GIMP/QGIS。

## 2. 判定
- **717-ok**：≥2/3 成功 + JSON/MD + check_status_numbers；**partial**：不足/桌面不可用。
