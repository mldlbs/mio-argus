# M582 结果：下一路线只读可行性扫描 **582-ok**——离线无 10⁷–10⁸ 预训练视觉骨干缓存（仅 Florence-2-base 0.23B 与 Qwen3-VL-8B 8B）；外观多样性采集需重构脚本（红/品红硬编码 + 固定位置范围）；推荐路线 B 先做 Inkscape 颜色/尺寸多样性试点；0 训练/0 采集

> 日期：2026-12-25（今日训练 6 次/72.62 分钟 cap 600；采集 6 cap null）　预注册：`M582_PREREG.md`（582-ok = 扫描 JSON + 文档 + check_status_numbers 通过）
> 成本：**0 训练、0 采集**；只读扫描 0.07s（不下载/不启动应用/不改数据）。

## 1. 扫描结果（`experiments/computer_use/m582_next_route_feasibility_scan.py` → `results/computer_use/m582_next_route_feasibility_scan.json`）

- 已安装：torch 2.11.0+cu128、torchvision 0.26.0+cu128、transformers 4.51.3；**timm / open_clip / clip 未安装**。
- 本地 HF 缓存（`C:\Users\gf191\.cache\huggingface\hub`）仅两个模型：
  - `models--microsoft--Florence-2-base` 930.3 MB（~0.23B 参数，超过 H' 10⁷–10⁸ 参数边界；且 M216 已关闭 Florence 线）；
  - `models--Qwen--Qwen3-VL-8B-Instruct` 17,545.9 MB（8B，基线/teacher 级，超界）。
- torch hub checkpoints 目录不存在（无 torchvision ImageNet/ResNet 等权重缓存）。
- **路线 A（预训练骨干）离线阻塞**：无 10⁷–10⁸ 可用预训练视觉骨干权重；需联网下载或放宽参数边界（未做）。
- **路线 B（外观多样性采集）可行但需脚本重构**：Task A 对象外观为各应用硬编码红/品红——Scribus `ProbeRed RGB(211,58,58)` + `detect_red`；Inkscape SVG rect `fill="#d33a3a"`（另 circle `#3366cc`）+ `central_red_component`；Blender `wait_magenta` + m411 blend/material 生成器；GIMP m551 的 `generic_center` 为 S>70,V>70 色相无关，但采集 setup/检测仍依赖红。位置/动作范围在 m544 `APPS` 中固定（`start_range/target_bounds/k_choices`），seed60/61/62 仅换 seed。改动点文件/行号已记录于 JSON（m544 13 hits、m545/m570_scribus 23、m547/m570_inkscape 15、m549/m570_blender 10、m411 22、m457 25、m403 28、m374 21、m551 14）。
- 建议：离线唯一可行方向是 B；先以 **Inkscape SVG** 做颜色/尺寸多样性试点（参数化 fill 颜色调色板 + 色相无关饱和目标检测器，复用 M550 边界忽略逻辑），干跑验证后新预注册采集；路线 A 需用户/预算决定是否允许下载或使用 >1e8 预训练骨干（且不重用 Florence）；否则记录 H' Phase-2 在当前条件下关闭边界。

## 2. 下一步（`M583`：外观多样性试点准备——Inkscape SVG 颜色多样性参数化采集脚本 + 只读验证色相无关检测器在既有红帧上与 M550 一致；0 训练/0 采集/不启动应用）

- 预注册草案：实现 `experiments/computer_use/m583_inkscape_color_diverse_prep.py`（只准备+只读验证，不 live 采集）：①复制/参数化 m547 采集脚本为颜色多样性版本（每任务从固定饱和色板选色：如 red #d33a3a / blue #3366cc / green #2e8b57 / orange #e07b00 / purple #8e44ad，几何/位置协议不变；截图目标检测改为色相无关“最大内部饱和连通块”函数，与 M550 detector 同逻辑；仅新输出命名 `m583_*`，不改既有脚本/数据）；②只读验证：在既有 Inkscape seed60/seed62 全红截图/目标模板上用新色相无关检测器复算中心，与 M550 `generic_center` 完全一致（数值 max diff ≤1e-9）且在 4 个合成色块小图（每色）检测中心正确，确认颜色参数可被通用检测器捕获；③ `--dry-run` 输出 20 任务色板分配与尺寸/位置合法性（不启动 Inkscape）；输出 `results/computer_use/m583_inkscape_color_diverse_prep.json` + `M583_RESULTS.md`；判定 **583-prep-ok = 检测器等价验证通过 + 脚本编译/dry-run 通过 + 文档/JSON + check_status_numbers 通过**；0 训练/0 采集；墙钟 ≤20 分钟。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M582：只读路线可行性扫描 **582-ok**（离线无 10⁷–10⁸ 预训练骨干缓存；仅 Florence-2-base/Qwen3-VL-8B；外观多样性需重构红/品红硬编码；推荐 Inkscape 颜色多样性试点；0 训练/0 采集） |
