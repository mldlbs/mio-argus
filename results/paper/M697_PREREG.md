# M697 预注册（crop v9：合并 97 真实截图 + 多语言词表 old80∪新 EN/CN ≤160 + Firefox 第二 holdout；1 训练 ≤90min；0 采集）

> 日期：2026-12-29（M696 采集 +20 截图/1050 标注：VS Code/Impress/Draw 新 train 数据，Firefox 129 英文标注适合做第二 holdout；旧中文 vocab80 与新英文 UI 0 匹配 → 本步测试真实数据扩展 + 多语言词表的直接效果）
> - `experiments/computer_use/m697_crop_v9_multilingual_newapps.py`：
>   1. 数据：合并 97 截图（M679+M683+M685+M686+M696，5262 标注）；Holdout = {sumatrapdf, firefox, explorer, obsidian, freecad}；Train 应用 = libreoffice_writer / libreoffice_calc / vlc / notepadpp / libreoffice_impress / libreoffice_draw / vscode。评测仅用词表内匹配标注（vocab 过滤捷径，不用 holdout 标签建词表）。
>   2. 词表 **vocab_new** = M687 旧 vocab80（checkpoint 原顺序）∪ 新增 train 应用标签（norm_label 后 count≥2、1≤len≤14、非捷径、大小写敏感中英混合）按频次补到总 **≤160**。
>   3. 模型 M687 `GuiGroundV5(V=len(vocab_new))`（~197k + 头部随 V 微增）；同 M687 协议 35 epochs、每 epoch 最多 1400 train 标注、batch32、Adam lr1e-3、seed0、温和增强（scale 0.9–1.1/亮度对比/噪声/模糊）。
>   4. 评估（冻结后）：
>      (a) **legacy 对比**：完全按 M687 协议在旧 4 数据集 holdout SumatraPDF 111 标注 ×3 裁剪（RandomState(29)）上评估（同 333 裁剪，直接对比 M687 42/333=12.61%）；
>      (b) **新词表 holdout SumatraPDF** 全匹配标注 ×3 裁剪；
>      (c) **holdout Firefox** 全匹配标注 ×3 裁剪（英文跨应用 leave-one-app-out）；
>      (d) train sanity 随机 400 标注 ×3 裁剪。
>      报告 top1-in-box、随机面积下界、命中词、按 app；JSON/MD + checkpoint `policy_gui_ground_m697_crop_v9.pt`；1 训练 ≤90min；0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。
> - **判定**：`697-ok` = 训练+四组评估+JSON/MD+check_status_numbers；若 legacy holdout 提升（目标 ≥16%，+25% rel）保留 crop v9，否则记录负边界并继续数据/任务闭环路线。

## 1. 边界
- 1 次训练 seed0 ≤90min；holdout 只评估不调参；0 采集；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **697-ok**：训练+评估+JSON/MD+check_status_numbers；**partial**：缺项。
