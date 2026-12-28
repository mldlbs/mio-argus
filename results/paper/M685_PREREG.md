# M685 预注册（真实数据扩容第二轮：VLC 弹出菜单标注合并 + Writer/Calc 更多对话框 + 窗口还原态布局；合并训练 crop v3；1 训练 ≤90min；0 采集）

> 日期：2026-12-28（M684 合并 data crop v2 holdout 持平 4.97%；瓶颈为真实数据少 + VLC popup 标注缺口 + 应用/状态多样性；本步扩数据并训练 crop v3）
> - `experiments/computer_use/m685_expand_v2_crop_v3.py`：
>   1. **安全捕获新状态**（菜单→Esc、对话框→Cancel/Esc、无状态/文件变更；只杀自启 pids；Explorer 仅 WM_CLOSE 新窗；Explorer UIA 第三次失败则记 blocker 停止该路线）：
>      - VLC：7 菜单（媒体/播放/音频/视频/字幕/视图/帮助）+ 工具 弹出菜单，**合并主窗 + Qt 弹出窗口 UIA 标注**（修复 M683 仅主窗 13 标注缺口）。
>      - LibreOffice Writer：窗口还原态（SW_RESTORE 布局变化）主窗；格式→字符 对话框、表格→插入表格 对话框（若菜单项/新窗可用则捕获+取消）。
>      - LibreOffice Calc：窗口还原态主窗；格式→单元格 对话框（捕获+取消）。
>      - Notepad++：Settings 菜单（含弹出项标注合并）。
>      新状态截图+标注写入 `artifacts/computer_use/m5v/noncanvas_ground/m685_screens/` 与 `results/computer_use/m685_real_dataset.json`。
>   2. **合并训练 crop v3**：合并 M679+M683+M685 标注 = 更多真实截图/标注；词表 train_apps 高频 top **80**（count≥2，过滤角落捷径标签 系统/最小化/还原/关闭/最大化/关闭窗口 及 关闭*；不用 holdout 标签）；`GuiGroundV2(vocab=80)` 从头训练 25 epochs（512×288 原生 1:1 随机偏移裁剪，每 epoch 最多 1200 标注，batch32 lr1e-3 pos_weight20 seed0；1 次训练 ≤90min）。
>   3. **评估**：holdout_apps SumatraPDF 全部匹配标注 ×3 裁剪 top1-in-box（含 M685 新状态若属 holdout）与 train_apps 抽样 400 标注×3 sanity；报告命中词分布/随机下界，对比 M684（holdout 17/342=4.97%）。
> - **判定**：`685-ok` = 扩容数据 + crop v3 训练评估 + JSON/MD + check_status_numbers；0 采集；不触碰 GIMP/QGIS；不宣称 10¹⁰。

## 1. 边界
- 1 次训练 seed0 ≤90min；holdout 仅评估不调参；0 采集；安全捕获；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 2. 判定
- **685-ok**：扩容 + 训练 + 评估 + JSON/MD + check_status_numbers；**partial**：缺项。
