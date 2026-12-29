# M741 结果：same-input 本地 Qwen3-VL-8B-Instruct 4-bit NF4 零样本基线 **741-ok（工程完成；Qwen 静态单步点击 hit 1/63=1.59%，0/21 目标 ≥2/3；对照 M740 394,720 参数集成 live 严格 60/63=95.24%、20/21 目标；0 训练/0 采集）**——在 M740 保存的完全相同 63 张 base 截图（6 应用 21 目标×3 trials）上，本地 Qwen 8B 4-bit（800×450 输入缩放 + 3.2× 坐标回缩，M676 协议）加载 21.9s、推理 63 张 elapsed 121.5s（gen 中位 1.31s/张，parse_fail 0）；唯一命中 VLC `视图(I) Alt+I` trial3 xy [114,11]→orig [364.8,35.2] in GT [336,23,52,22]；其余 Calc 0/15、Draw 0/9、Impress 0/6、SumatraPDF 0/6、Writer 0/9、VLC 1/18

> 日期：2026-12-30（M740 小集成 20/21 目标 live 严格 60/63 后，按预注册 `M741_PREREG.md` 做 H' 要求的 same-input 本地 Qwen3-VL-8B 4-bit 对照；blocking-instrument；0 训练/0 采集，离线 GPU）
> 成本：0 训练/0 采集；离线 GPU 推理 elapsed 121.5s（加载 21.9s + 63 张 gen 合计 83.8s，中位 1.31s/张）；无桌面交互；不改任何 checkpoint/应用。

## 1. 结果（`experiments/computer_use/m741_qwen3vl8b_sameinput_m740_screens.py` → `results/computer_use/m741_qwen3vl8b_sameinput_m740_screens.json`）
| 应用 | 试次 n | Qwen 4-bit 零样本命中 | 命中率 | M740 集成 live 严格 | 对比 |
|---|---:|---:|---:|---:|---|
| VLC | 18 | **1** | 5.56% | 18/18 | 唯一命中：视图 r3 [114,11]→[364.8,35.2] in GT [336,23,52,22] |
| Writer | 9 | 0 | 0% | 9/9 | — |
| Calc | 15 | 0 | 0% | 15/15 | — |
| Impress | 6 | 0 | 0% | 6/6 | — |
| Draw | 9 | 0 | 0% | 9/9 | — |
| SumatraPDF | 6 | 0 | 0% | 3/6（打开 3/3、打印 0/3） | Qwen 打开/打印均 0/6 |
| **合计** | **63** | **1（1.59%）** | **0/21 目标 ≥2/3** | **60/63（95.24%），20/21 目标** | 同 63 截图/21 目标 |
- **协议**：M740 JSON 的 63 条 trial 记录（`screenshot_base` + 离线 `uia_gt_rect`/role）；本地 HF 缓存 Qwen3-VL-8B-Instruct 4-bit NF4（`load_in_4bit`, `bnb_4bit_quant_type='nf4'`, compute fp16, `device_map='cuda'`, offline）；截图 resize 800×450 bilinear；prompt `Click the '<target>' <role>. The screenshot is 800x450 pixels. Reply with only the pixel coordinates x,y.`；`max_new_tokens=12, do_sample=False`；解析前两整数 ×3.2 回缩到 2560×1440，落 GT 矩形记 hit；parse_fail=0。
- **对照（同输入/同 63 截图与目标，但 Qwen 是静态单步零样本，不是 live 闭环）**：394,720 参数 M687+M698 集成 live guarded 套件 v6 严格 **60/63（95.24%）**、operational 60/63、restored 63/63、20/21 目标达标、guard_violations=0、infer 0.76–0.98s/步；本地 Qwen3-VL-8B 4-bit 零样本静态点击 **1/63（1.59%）**、0/21 目标达标；即使 8B（远小于 10^10，但远大于 394k 参数）零样本也远低于小集成。与 M667/M676（8B 4-bit 在 GIMP/40-query 0/40）方向一致。
- **诚实边界**：① Qwen3-VL-8B 4-bit 是 8B，不是 10^10；10^10 本地无权重且离线不可下载 → 10^10 效果/成本对照仍为 boundary，未测；② Qwen 输入 800×450 下采样限制小字/小图标（M676 记录 2560×1440 全分辨率曾超 90min cap）；③ 本轮 Qwen 为静态单步点击，不是相同 live 闭环协议；④ 小集成 live 结果包含通用 client-area 掩码护栏 + 反馈恢复；下步 M742 做同协议 live Qwen baseline 以闭合协议差异。

## 2. 下一步（M742，0 训练/0 采集；same-protocol live Qwen3-VL-8B-Instruct 4-bit NF4 基线：21 目标×3=63 live trials；blocking-instrument）
- **同协议 live Qwen baseline**：使用与 M740 相同的 6 应用 21 目标 63 trials live guarded 流程（VLC/Writer/Calc/Impress/Draw/SumatraPDF 启动/反馈/Esc/WM_CLOSE/恢复/清理；client-area 掩码护栏适用于小模型；Qwen 不能掩码热图，改为预测后同样检查前台 client 矩形：`pred_in_client=False` 则记录 `out_of_client_no_click` 拒绝点击（不计 guard_violation），仅 client 内点击；点击前后非自己新窗快照 guard；其余同 M740）；每 trial 实时抓 2560×1440 截图→resize 800×450→Qwen 4-bit NF4 一次贪心生成坐标→×3.2 回缩→按上述安全规则点击→等 1.2s→通用新窗/float32 pd_after>0.01 反馈→Esc→WM_CLOSE 自己新窗→恢复校验 pd_restore<0.05；输出 `m742_qwen3vl8b_live_sameprotocol.json` + MD：63 trials strict/operational/restored、pred_in_client/out_of_client 拒绝数、guard_violations、每目标/每应用命中、infer 统计，与 M740 小集成 live 60/63（20/21 目标）同协议对照；判据 `742-ok` = 工程完成 63 trials + JSON/MD 完整，安全约束 guard_violations=0 且无非自己新窗（预期 Qwen strict 很低，约 0–3/63）；预计 ~21–24min live/eval（Qwen 推理 ~1.3s×63 与 app 启动并行）；0 训练/0 采集；仅自己进程/temp 清理；10^10 仍为未测 boundary。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M741：same-input Qwen3-VL-8B-Instruct 4-bit NF4 零样本基线 **741-ok**（M740 同 63 张 base 截图/21 目标：Qwen hit 1/63=1.59%，0/21 目标 ≥2/3；VLC 视图 r3 唯一命中；parse_fail 0；加载 21.9s，elapsed 121.5s，gen 中位 1.31s/张；对照 M740 394,720 参数集成 live strict 60/63 20/21 目标 guard 0；0 训练/0 采集；下一步 M742 同协议 live Qwen baseline） |
