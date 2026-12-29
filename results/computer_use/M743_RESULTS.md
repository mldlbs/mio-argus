# M743 结果：Qwen3-VL-8B-Instruct 4-bit NF4 同输入 **1600×900** 静态分辨率对照 **743-ok（1600×900 无 OOM 实际使用；hit 6/63=9.52%，2/21 目标 ≥2/3；parse_fail 0；0 训练/0 采集；离线 GPU 257.8s≈4.3min）**——同一批 63 张 M740 base 截图/21 目标上，Qwen 从 800×450 的 1/63（0/21 目标）提升到 1600×900 的 6/63（2/21 目标：VLC `媒体(M) Alt+M` 3/3、SumatraPDF `打开` 3/3；其余 19 目标 0/3）；但仍远低于 M740 394,720 参数 M687+M698 集成 live guarded **60/63（95.24%）、20/21 目标、restored 63/63、guard 0** → 分辨率提升不完全解释 8B 4-bit 与小集成的差距

> 日期：2026-12-30（M741 静态 800×450 Qwen 1/63、M742 live 800×450 Qwen 1/63 后，按预注册 `M743_PREREG.md` 做 1600×900 公平性控制，排除 800×450 下采样过度削弱 8B 的质疑）
> 成本：0 训练/0 采集；离线 GPU elapsed 257.8s（加载 11.9s + 63 张 gen 合计 227.4s，中位 3.61s/张；1600×900 无 OOM，未用 fallback 1280×720）；无桌面交互；不改 checkpoint/应用。

## 1. 结果（`experiments/computer_use/m743_qwen3vl8b_resolution_control.py` → `results/computer_use/m743_qwen3vl8b_1600x900_sameinput.json`）
| 设置/方法 | 输入分辨率 | 模型/参数 | 命中 | 目标达标（≥2/3） | 备注 |
|---|---|---:|---:|---:|---|
| M741 Qwen3-VL-8B 4-bit 静态（同输入） | 800×450 | 8B 4-bit NF4 | 1/63（1.59%） | 0/21 | 唯一命中 VLC 视图 r3 |
| **M743 Qwen3-VL-8B 4-bit 静态（同输入，本步）** | **1600×900（4×像素）** | 8B 4-bit NF4 | **6/63（9.52%）** | **2/21** | **VLC 媒体(M) Alt+M 3/3（[17.6,35.2] in [0,23,60,22]）+ SumatraPDF 打开 3/3（[19.2,40.0] in [2,26,28,26]）；parse_fail 0** |
| M742 Qwen3-VL-8B 4-bit live 同协议 | 800×450 | 8B 4-bit NF4 | 1/63（1.59%） | 0/21 | 唯一命中 VLC 视图 r3；operational 31/63；restored 52/63；拒绝 8 |
| **M740 M687+M698 集成 live guarded** | **全分辨率滑窗（2560×1440）** | **394,720（0.39M）** | **60/63（95.24%）** | **20/21** | operational 60/63；restored 63/63；guard 0；infer 0.76–0.98s |
- **逐应用（M743 Qwen 1600×900 静态）**：VLC 3/18（16.67%）、SumatraPDF 3/6（50%）、Calc 0/15、Writer 0/9、Draw 0/9、Impress 0/6。
- **协议**：同 M741 的 63 条 M740 trial 记录/same screenshots/同 prompt/同 greedy max_new_tokens=12，仅输入 resize 从 800×450 改为 1600×900（2× 线分辨率、4× 像素；坐标缩放 1.6,1.6）；本地 Qwen3-VL-8B-Instruct 4-bit NF4 offline；parse_fail=0；实际输入 [1600,900]，fallback_used=false（未触发 1280×720）。
- **结论**：① 分辨率确实影响 Qwen：1600×900 把 hit 从 1/63 提到 6/63、目标达标 0/21→2/21（VLC 媒体、Sumatra 打开各 3/3），说明 M741/M742 的 800×450 下采样低估了 8B 能力；② 但即使 4× 像素的 1600×900，Qwen 8B 4-bit 静态零样本仍只有 6/63（9.52%）/2/21 目标，远低于 394,720 参数 M687+M698 集成 live guarded 60/63（95.24%）/20/21 目标（小集成使用全分辨率滑窗 + client-area 护栏 + 通用反馈恢复）；③ 为彻底闭合“分辨率 + 协议”两差异，M744 做 **1600×900 同协议 live Qwen baseline**。
- **诚实边界**：① Qwen3-VL-8B 是 8B 非 10¹⁰；10¹⁰ 本地无权重/离线不可下载 → 10¹⁰ 对照仍为未测 boundary；② M743 是静态单步点击，非 live 闭环；③ 1600×900 仍低于原始 2560×1440（M676 记录全分辨率曾超 90min cap）；④ 不宣称 screenshot-only 通用 GUI 已解。

## 2. 下一步（M744，0 训练/0 采集；1600×900 同协议 live Qwen3-VL-8B-Instruct 4-bit 基线：21 目标×3=63 live trials；blocking-instrument）
- **同协议 live + 1600×900 公平基线**：复用 M742 same-protocol live 脚本/流程（M739/M740 启动/反馈/恢复/非自己新窗 guard/client 外拒绝），仅将 Qwen 输入从 800×450 改为 **1600×900**（prompt `The screenshot is 1600x900 pixels`，坐标×1.6 回缩）；同 6 应用 21 目标 63 trials；输出 `m744_qwen3vl8b_live_1600x900.json` + MD，报告 strict/operational/restored/refusals/parse_fail/guard/nonown/infer 与 per-target/per-app，与 M740 小集成 live 60/63（20/21 目标）及 M743 静态 1600×900（6/63）对照；判据 `744-ok` = 工程完成 63 trials + JSON/MD 且 guard_violations=0 且 nonown=0（预期 Qwen strict 约 3–8/63，仍远低于 60/63）；0 训练/0 采集；预计 ~24–28min live（Qwen gen ~3.6s×63 + app 启动）；10¹⁰ 仍 boundary 未测。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M743：Qwen3-VL-8B 4-bit 同输入 1600×900 静态分辨率对照 **743-ok**（无 OOM fallback false；hit 6/63=9.52%，2/21 目标：VLC 媒体 3/3 + SumatraPDF 打开 3/3；parse_fail 0；加载 11.9s、gen 中位 3.61s/张、elapsed 257.8s；对照 M741 800×450 1/63 0/21 目标、M742 live 800×450 1/63、M740 集成 live 60/63 20/21 目标；分辨率提升不解释差距；0 训练/0 采集；下一步 M744 1600×900 同协议 live Qwen baseline） |
