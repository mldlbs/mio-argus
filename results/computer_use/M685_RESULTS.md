# M685 结果：真实数据扩容第二轮 + 合并 crop v3 **685-ok / holdout 与 train 均提升**——新增 15 截图/574 标注（VLC 8 菜单合并弹出窗标注 150、Writer 对话框 274、Calc 124）；合并 65 截图/1602 匹配标注训练 55,552 参数 `GuiGroundV2(vocab=80)` 25 epochs（79.5s）；holdout SumatraPDF **23/333=0.0691**（随机 0.01958，3.53×；M684 17/342=0.0497）；train sanity **693/1200=0.578**（M684 0.409）；0 采集

> 日期：2026-12-28（M684 合并 crop v2 holdout 持平 4.97%；本步修 VLC popup 标注缺口 + 更多 LO 对话框/还原窗口布局 + crop v3）　预注册：`M685_PREREG.md`（685-ok = 扩容数据 + crop v3 训练评估 + JSON/MD + check_status_numbers）
> 成本：**1 次训练**（train 79.5s=1.33min；总 168.2s 含捕获）；0 采集；55,552 参数（<10⁸）；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m685_crop_v3.pt`（gitignored）。

## 1. 新数据（`results/computer_use/m685_real_dataset.json`，`experiments/computer_use/m685_expand_v2_crop_v3.py`）
- **15 张新截图 / 574 标注**（安全捕获，无状态变更/无残留）：
  - VLC 8 菜单（媒体/播放/音频/视频/字幕/工具/视图/帮助）**合并主窗 + Qt 弹出窗 UIA 标注**：150 标注（修复 M683 仅主窗 13 标注缺口）；
  - Notepad++ Settings 菜单（含弹出项标注）26；
  - LibreOffice Writer 3：还原窗口布局 main_restored 82、`格式→字符` 对话框 **171**、`表格→插入表格` 对话框 21；
  - LibreOffice Calc 2：还原窗口布局 main_restored 86、`格式→单元格` 对话框 38；
  - Explorer main_retry2 **0 控件**（第三次 UIA 失败 → 按 §5 停止 Explorer UIA 路线并记录 blocker）。

## 2. 合并 crop v3 训练与评估（`results/computer_use/m685_crop_v3.json`）
- 合并 M679+M683+M685 = **65 截图 / 1602 匹配标注**（train_apps 1491，holdout SumatraPDF 111；m679 1318/m683 94/m685 190）；词表 train_apps top 80（过滤捷径，不用 holdout 标签）；`GuiGroundV2(vocab=80)` 55,552 参数，25 epochs、batch32、lr1e-3、seed0；BCE 0.39789(ep1)→0.03556(ep25)。
| 评估 | M685 crop v3 | M684 crop v2 | M682 crop v1 |
|---|---:|---:|---:|
| **holdout SumatraPDF 裁剪（×3=333）** | **23/333 = 0.0691**（随机 0.019583，3.53×） | 17/342=0.0497 | 17/336=0.0506 |
| 命中词分布 | `打开`10、`修改日期`6、`帮助`3、`名称`2、`类型`1、`大小`1（多样非捷径） | 打印/帮助/打开/修改日期… | 打开/帮助/修改日期/本地磁盘 |
| **train_apps 裁剪 sanity（400×3=1200）** | **693/1200 = 0.578**（随机 0.012084，47.8×；Calc 156/285、Writer 342/576、NPP 78/141、VLC 117/198） | 491/1200=0.409 | 345/750=0.460 |
- 结论：**真实数据扩容（+15 状态/574 标注，尤其 Writer 字符对话框 171 标注与 VLC 弹出菜单标注）带来首轮明确提升**：holdout +39% 相对（4.97%→6.91%），train sanity 0.409→0.578；命中词仍多样非捷径（打开/修改日期/帮助/名称/类型/大小）。但 holdout 绝对命中 6.9% 仍低、仅 SumatraPDF 单一应用 111 标注、新应用 UIA 0/Explorer 第三次失败停止。
- 诚实边界：crop 评估非全屏定位；55k 参数小模型；真实数据仍少；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M686）
- 数据扩容第三轮 + crop v4：继续安全捕获 Writer（格式→段落/样式/工具→字数统计等对话框、不同窗口尺寸）、Calc（插入→函数/图表等对话框/更多菜单）、Notepad++（查找/替换对话框、Search/View 菜单更多态）、VLC（open/prefs 子页?）、SumatraPDF（视图/缩放状态）目标 ≥15 新状态/≥500 标注；合并训练 crop v4（词表 top 80/100、30 epochs、或加轻量多尺度裁剪 512×288+384×216 训练），复测 holdout SumatraPDF 与 train sanity；1 训练 ≤90min，0 采集。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-28 | v1.0 | M685：真实数据扩容第二轮 + crop v3 **685-ok（提升）**（15 截图/574 标注；VLC popup 标注修复、Writer 字符/插入表格、Calc 单元格对话框、还原窗口布局；Explorer UIA 第 3 次失败停止；65 截图/1602 匹配训练 55,552 参数 25ep 79.5s；holdout SumatraPDF 23/333=0.0691 vs 随机 0.0196，train 693/1200=0.578；1 训练 0 采集 168.2s） |
