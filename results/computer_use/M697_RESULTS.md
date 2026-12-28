# M697 结果：crop v9（97 真实截图 + 多语言词表 old80∪新 80=160 + Firefox 第二 holdout） **697-ok（负结果）**——legacy holdout SumatraPDF **23/333=6.91%**（M687 42/333=12.61%，−45%）；新词表 SumatraPDF 21/375=5.60%；Firefox holdout **2/36=5.56%**（随机 2.53%，2.19×）；train sanity 863/1200=71.92%（M687 75.58%）；1 训练 259.0s（4.32min）、0 采集

> 日期：2026-12-29（M696 采集 +20 截图/1050 标注后，测试合并 97 截图 + 多语言词表 + Firefox 第二 holdout；预注册 `M697_PREREG.md`；697-ok = 训练+四组评估+JSON/MD+check_status_numbers）
> 成本：**1 次训练**（train 259.0s=4.32min；eval 4.1s；总 267.9s=4.47min）；0 采集；模型 `GuiGroundV5(V=160)` 207,680 参数（<10⁸）；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m697_crop_v9.pt`（gitignored）。

## 1. 设置（`experiments/computer_use/m697_crop_v9_multilingual_newapps.py` → `results/computer_use/m697_crop_v9.json`）
- 数据：合并 97 截图（M679+M683+M685+M686+M696，5262 标注）→ 词表匹配 3075（train 2937：NPP 268、VLC 236、Writer 1175、Calc 1096、VS Code 12、Impress 79、Draw 71；holdout 138：SumatraPDF 125、Firefox 12、Obsidian 1）。Holdout = {sumatrapdf, firefox, explorer, obsidian, freecad}。
- 词表 vocab_new = M687 旧中文 vocab80 ∪ 新 train 应用（含 VS Code/Impress/Draw）高频标签 80 个 = **V=160**（新增：基本形状17、File 16、Edit 16、Search 16、View 16、Language 16、Run 16、Encoding 14、Settings 14、Tools 14、Macro 14、Plugins 14、Window 14、`?` 14、`＋` 14、`▼` 14、`✕` 14、new 1 14、页眉与页脚 14…；中英+符号混合）。
- 训练：`GuiGroundV5(V=160)` 207,680 参数；同 M687 协议 35 epochs、每 epoch ≤1400 标注随机偏移+温和增强、batch32、Adam lr1e-3、seed0；BCE 0.02923（M687 0.02906）。
- 评估：① legacy M687 完全同协议 holdout SumatraPDF 111 标注/333 裁剪；② 新词表 holdout SumatraPDF 全匹配 125 标注/375 裁剪；③ holdout Firefox 12 标注/36 裁剪；④ train sanity 400 标注/1200 裁剪。

## 2. 结果
| 评估 | M697 crop v9 (207,680 params, V=160, 97 screens) | M687 crop v5 (197,360 params, V=80, 77 screens) |
|---|---:|---:|
| **legacy holdout SumatraPDF 333 裁剪** | **23/333 = 0.0691**（随机 0.019662，3.51×；**−45% vs M687**） | **42/333=0.1261**（6.41×，最佳） |
| 命中词（legacy） | 名称6、修改日期5、打开4、类型4、帮助3、大小1 | 打开16/修改日期13/名称7/帮助3/类型2/大小1 |
| **新词表 holdout SumatraPDF 375 裁剪** | **21/375 = 0.0560**（随机 0.0182，3.08×） | — |
| **holdout Firefox 36 裁剪（英文跨应用）** | **2/36 = 0.0556**（随机 0.025334，2.19×；命中 Search 2） | — |
| **train sanity 1200 裁剪** | **863/1200 = 0.7192**（Calc 339/441=0.769、Draw 17/27=0.630、Impress 36/39=0.923、Writer 340/480=0.708、NPP 90/126=0.714、VLC 41/84=0.488、VS Code 0/3） | 907/1200=0.7558 |
- 结论：① 数据增加 26%（截图 77→97、匹配标注 1987→3075）+ 词表扩到 160（中英符号混合）+ Firefox 第二 holdout **未提升、反而明显拉低 legacy holdout（12.61%→6.91%）与 train sanity（75.58%→71.92%）**；② Firefox 英文跨应用 holdout 仅 2/36（命中 Search 2），略高于随机 2.53% 但极弱（仅 12 标注/36 裁剪，样本噪声大）；③ 可能原因：词表翻倍（160 类，含 `?`/`＋`/`▼`/`✕`/new 1 等噪声标签与英文标签竞争输出通道）+ 新 UIA 标注噪声/域混合（VS Code 仅 12 匹配、Firefox 12），并非单纯数据变多；需要**控制变量消融**区分数据 vs 词表稀释。
- 诚实边界：holdout SumatraPDF 111/125 标注、Firefox 12 标注（英文 UIA 匹配极少，源于 1050 新标注中仅少量规范短标签）；不宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M698，1 训练 ≤90min，0 采集）
- **crop v10 消融：旧 vocab80 不变 + 合并 97 截图新中文数据**（隔离“数据扩展”与“多语言词表稀释”两个变量）：
  - Holdout = {sumatrapdf, firefox, explorer, obsidian, freecad}；Train = Writer/Calc/VLC/NPP/Impress/Draw 在 M687 旧 vocab80 下匹配的标注（预计 ~2009 = 1876 + Impress 62 + Draw 57 + VLC 9 + NPP 5；VS Code/Firefox 英文 0 匹配自然不入 train）；V=80 保持 `GuiGroundV5(80)` 197,360 参数；35 epochs、batch32、lr1e-3、seed0、同 M687 增强与采样。
  - 评估：legacy M687 holdout SumatraPDF 111 标注/333 裁剪（同 333 裁剪直接对比 M687 12.61%）；新数据下 SumatraPDF holdout 匹配标注裁剪；train sanity 400 标注/1200 裁剪。
  - 判定：若 M698 恢复/超过 M687 12.61% → 说明 M697 下滑主因是词表/噪声稀释，后续可做受控词表过滤（仅 CJK/去符号）扩展；若仍低于 M687 → 真实新数据（Impress/Draw/NPP/VLC 新状态）本身有域/标签噪声，需清理标注再训。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M697：crop v9 97 截图+多语言 V=160+Firefox 第二 holdout **697-ok（负结果）**（legacy holdout 23/333=6.91% vs M687 12.61%；newvocab SumatraPDF 21/375=5.60%；Firefox 2/36=5.56%；train 863/1200=71.92%；259.0s=4.32min 1 训练 0 采集；下一步 M698 旧 vocab80+97 截图消融） |
