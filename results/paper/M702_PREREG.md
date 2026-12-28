# M702 预注册（crop v11 去重 GT 重训：按屏 dedup-first 去 UIA 网格重复副本 + 诚实拆分评估；1 训练 ≤90min；0 采集）

> 日期：2026-12-29（M700 发现训练集 915/5262=17.39% 重复标签标注；M687 唯一标签 15/36=41.67% vs 重复标签 27/297=9.09%；M701 关闭 OCR 路线；本步测试去除重复 GT 噪声能否提升诚实 grounding）
> - `experiments/computer_use/m702_crop_v11_dedup.py`：
>   1. 数据：合并 97 截图（M679+M683+M685+M686+M696），旧中文 vocab80 固定 V=80；Holdout={sumatrapdf,firefox,explorer,obsidian,freecad}；Train 应用 Writer/Calc/VLC/NPP/Impress/Draw 的旧词表匹配标注按屏 **dedup-first** 去重（同屏同 norm_label 仅保留首次标注，去掉 UIA 文件列表/对话框重复副本；报告去重前后 train 标注数）。
>   2. 模型 `GuiGroundV5(80)` 197,360 参数；同 M687 协议 35 epochs、每 epoch ≤1400 train 标注随机偏移+温和增强、batch32、Adam lr1e-3、seed0。
>   3. 评估（冻结后）：
>      (a) **legacy M687 holdout 111 标注/333 裁剪**（完全同 M687/M700 协议 RandomState(29)）→ 总体 + 重复标签/唯一标签/dedup_first/non_first 拆分（对照 M687：42/333=12.61%、dup 27/297=9.09%、unique 15/36=41.67%、dedup_first 17/51=33.33%、non_first 25/282=8.87%）与按词命中；
>      (b) 旧词表 holdout SumatraPDF 全部匹配标注按屏 dedup-first ×3 裁剪（RandomState(129)）；
>      (c) train dedup sanity：从去重训练集随机 400 标注×3 裁剪（RandomState(329)）。
>   4. 输出 JSON/MD + checkpoint `policy_gui_ground_m702_crop_v11_dedup.pt`；1 训练 ≤90min；0 采集；不修改原数据集；不触碰 GIMP/QGIS；不宣称 10¹⁰。
> - **判定**：`702-ok` = 训练+评估+JSON/MD+check_status_numbers；若 dedup_first/unique/overall 超过 M687（dedup_first >33.33% 或 unique >41.67% 或 legacy overall >12.61%）保留 crop v11，否则记录负边界并按 next_action 转 UIA/闭环 live 通用 GUI 任务。

## 1. 边界
- 1 次训练 seed0 ≤90min；holdout 只评估不调参；0 采集；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **702-ok**：训练+评估+JSON/MD+check_status_numbers；**partial**：缺项。
