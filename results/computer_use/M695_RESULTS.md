# M695 结果：端到端微调 Florence DaViT 90.4M + 289k 上采样 per-word 头 **695-ok（负结果：holdout 10.81%，train 升到 81.58%，过拟合加剧）**——total 90,657,104 <10⁸；holdout SumatraPDF 36/333=10.81%（低于 M687 12.61% 与 M694 冻结 11.71%）；train sanity 979/1200=81.58%；1 训练 882.3s（14.71min）、0 采集

> 日期：2026-12-29（M694 冻结 DaViT 11.71% 与 M687 12.61% 持平略低；本步检验解冻 90.4M 视觉塔端到端微调）　预注册：`M695_PREREG.md`（695-ok = 微调训练+评估+JSON/MD+check_status_numbers）
> 成本：**1 次训练**（train 882.3s=14.71min；eval 32.9s；总 919.6s=15.33min）；0 采集；总参数 **90,657,104 <10⁸**（DaViT 90,368,000 全部解冻 + 头 289,104）；checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m695_davit_ft.pt`（~363MB，gitignored）。

## 1. 设置（`experiments/computer_use/m695_davit_e2e_finetune_crop.py` → `results/computer_use/m695_davit_e2e_finetune_crop.json`）
- 模型 `DavitFineTune`：Florence-2-base `vision_tower` DaViT（90,368,000 参数，全部解冻）+ `DavitHead`（289,104 参数：tokens [B,144,1024]→[B,1024,9,16]→Conv1×1 1024→128→ReLU→双线性上采样 ×8 至 72×128（4px cell）→Conv3×3 128→128→ReLU→Conv1×1 128→80）。
- 训练：M687 数据协议（77 截图/1876 train_apps/111 holdout SumatraPDF 匹配，vocab80 过滤捷径）；每 epoch 随机选最多 1400 train 标注 ×1 随机偏移+温和增强 crop（scale 0.9–1.1/亮度对比 0.8–1.2/噪声 0.02/模糊 p0.2）；batch8、bf16 autocast、10 epochs（10×175=1750 步）、Adam 分组 lr（backbone 1e-5/head 1e-3）、wd=0、seed0；BCE 0.17722→0.02038（持续下降，未早停）；batch 循环内 60min 强制守卫未触发；训练后冻结模型按 M687 完全相同固定裁剪评估（holdout 333 / train sanity 1200，eval bs16 bf16）。

## 2. 结果
| 评估 | M695 DaViT e2e FT (90.66M) | M694 frozen (90.66M) | M687 from-scratch (197k) |
|---|---:|---:|---:|
| **holdout SumatraPDF 333 裁剪** | **36/333 = 0.1081**（随机 0.019662，5.50×） | 39/333=0.1171 | **42/333=0.1261**（最佳） |
| 命中词 | 名称10、修改日期9、大小5、类型5、图库3、帮助2、打开2 | 名称13/修改日期9/大小6/类型6/打开3/帮助1/打印1 | 打开16/修改日期13/名称7/帮助3/类型2/大小1 |
| **train sanity 1200** | **979/1200 = 0.8158**（Calc 332/426=0.779、Writer 570/663=0.860、VLC 77/111=0.694） | 779/1200=0.6492 | 907/1200=0.7558 |
- 结论：① 端到端微调把 train sanity 推到 81.58%（超过 M687 75.58%、M694 64.92%），但 **holdout 反降至 10.81%**（比 M687 −14%、比 M694 冻结 −8%）→ 90M 预训练塔在 1876 条真实标注上全量微调迅速过拟合训练应用（Writer/Calc），跨应用泛化无改善；② 冻结 DaViT（M694 11.71%）≈ 从零 197k CNN（M687 12.61%），微调更差 → 预训练视觉语义特征这条杠杆在本数据规模下为负结果；③ 与 M688/689/690/693 一致：容量/正则/增强/Web 合成/预训练微调均未突破 M687 12.61%，**瓶颈是真实标注数据量与应用/状态多样性**（77 截图、train 仅 Writer/Calc/VLC/NPP 4 应用、holdout 仅 SumatraPDF 1 应用 111 标注）。
- 诚实边界：holdout 仅 SumatraPDF 111 标注（333 裁剪）；未宣称 screenshot-only 通用 GUI 已解或 10¹⁰。

## 3. 下一步（M696，§5 换路到真实数据/应用覆盖）
- **真实应用数据扩展 round 4（采集会话，预注册；0 训练）**：面对唯一瓶颈（真实标注少、应用/状态窄），优先扩展：
  1. 新应用：**VS Code**（Electron/Chromium UIA 可读，M674/M675 已证实有 UIA 控件；采集主窗口/命令面板/菜单/对话框）作为新增应用（可设第 2 个 holdout 或先评估覆盖）；**Firefox**（启用无障碍后 UIA 标注：主窗口/菜单/设置页/对话框）；**Obsidian**（`--force-renderer-accessibility`）；可行时再装便携原生 Win32 应用（WinMerge 等开源便携版）。
  2. 已有应用更多状态：LibreOffice Impress/Draw + Writer/Calc 更多对话框/菜单；Notepad++ 设置菜单/快捷键/插件对话框；VLC 首选项；SumatraPDF（holdout）更多真实状态（菜单/查找/属性/缩放）以缓解 holdout 仅 open_dialog 主导。
  3. 仅采集与标注（UIA + 截图）合并为 `m696_real_dataset.json`，不训练；检查桌面会话可用、仅关闭自己启动的进程、临时 profile 清理；评估各 app 匹配词表标注数。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-29 | v1.0 | M695：DaViT 90.4M+289k 头端到端微调 **695-ok（负结果）**（total 90,657,104<10⁸；holdout 36/333=10.81% vs M687 12.61%/M694 11.71%；train 979/1200=81.58% 过拟合加剧；10ep batch8 bf16 882.3s=14.71min 1 训练 0 采集；下一步 M696 真实数据/应用扩展采集） |
