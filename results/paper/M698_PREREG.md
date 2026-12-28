# M698 预注册（crop v10 控制变量消融：旧中文 vocab80 不变 + 97 截图新匹配数据 ~2009 train；1 训练 ≤90min；0 采集）

> 日期：2026-12-29（M697 将数据 77→97 截图与词表 80→160 同时改变，legacy holdout 12.61%→6.91%；本步固定 V=80 旧词表，仅加入 M696 新截图中文匹配标注，隔离“数据扩展”与“词表稀释”）
> - `experiments/computer_use/m698_crop_v10_oldvocab97.py`：
>   1. 数据：合并 97 截图（M679+M683+M685+M686+M696），词表固定为 M687 checkpoint 的 **旧中文 vocab80**（V=80）；Holdout = {sumatrapdf, firefox, explorer, obsidian, freecad}；Train 应用 = Writer/Calc/VLC/NPP/Impress/Draw 中旧词表匹配标注（预计 **2009** = 旧 1876 + Impress 62 + Draw 57 + VLC 9 + NPP 5）；VS Code/Firefox 英文标签 0 匹配自然不入 train；holdout 匹配预计 117（SumatraPDF 111+6，Obsidian 1，Firefox 0）。
>   2. 模型 `GuiGroundV5(80)` 197,360 参数（与 M687 完全同架构）；同 M687 协议 35 epochs、每 epoch ≤1400 train 标注随机偏移+温和增强（scale 0.9–1.1/亮度对比/噪声/模糊）、batch32、Adam lr1e-3、seed0。
>   3. 评估（冻结后）：(a) **legacy** 完全同 M687 协议旧 4 数据集 holdout SumatraPDF 111 标注×3 裁剪（RandomState(29)）→ 直接对比 M687 42/333=12.61%；(b) 97 截图下旧词表 holdout SumatraPDF 全匹配 117 标注×3 裁剪（RandomState(129)）；(c) train sanity 随机 400 标注×3 裁剪（RandomState(329)）。
>      报告 top1-in-box、随机面积下界、命中词、按 app；JSON/MD + checkpoint `policy_gui_ground_m698_crop_v10.pt`；1 训练 ≤90min；0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。
> - **判定**：`698-ok` = 训练+评估+JSON/MD+check_status_numbers；若 legacy holdout 恢复/超过 M687 12.61%（目标 ≥12.6%，≥16% 新最佳）→ 证明词表稀释主因；若仍低 → 新数据标注噪声/域问题。

## 1. 边界
- 1 次训练 seed0 ≤90min；holdout 只评估不调参；0 采集；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **698-ok**：训练+评估+JSON/MD+check_status_numbers；**partial**：缺项。
