# M741 预注册（same-input 本地 Qwen3-VL-8B-Instruct 4-bit 零样本基线：M740 保存的 21 目标×3=63 张 base 截图；blocking-instrument 补 H' 同输入对照；0 训练/0 采集）

> 日期：2026-12-30（M740 394,720 参数 M687+M698 集成在 6 应用 21 目标 63 trials live guarded 套件达 20/21 目标、严格 60/63、operational 60/63、restored 63/63、guard 0；H' 假设要求 same-input/protocol comparison vs local Qwen3-VL-8B 4-bit（8B；10^10 本地不可用/离线边界）；M676 仅 40-query 0/40 小样本基线；本步在同一 63 张 M740 base 截图/同 21 目标集合上补全同输入对照）
> 本轮（2026-12-30 04:38:56 起）距 last_run 2026-12-30T04:30:05 仅 8m51s <20min → 防抖动窗口，仅写预注册+脚本+state prep，不启动推理；M741 执行留待下一轮（≥20min）。
> - `experiments/computer_use/m741_qwen3vl8b_sameinput_m740_screens.py`（0 训练/0 采集；离线 GPU 推理；不触碰桌面/应用；复用 M740 JSON + artifacts base 截图）：
>   1. 输入 = `results/computer_use/m740_ensemble_full_suite_v6_guarded.json` 的 63 条 trial 记录：每行取 `app`、target（key `app:target` 的 target）、`screenshot_base`、离线 `uia_gt_rect`、`uia_gt_role`（共 6 应用 21 目标×3 trials；校验 63 张图存在）。
>   2. 使用 M676 已验证本地协议：环境 `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`；从本地 HF 缓存 `models--Qwen--Qwen3-VL-8B-Instruct/snapshots/*` 加载 `AutoProcessor` + `Qwen3VLForConditionalGeneration` 4-bit NF4（`BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4', bnb_4bit_compute_dtype=torch.float16)`，`device_map='cuda'`，`local_files_only=True`）；截图 resize 到 800×450 bilinear；prompt：`Click the '<target>' <role>. The screenshot is 800x450 pixels. Reply with only the pixel coordinates x,y.`；`max_new_tokens=12, do_sample=False`；解析前两个整数为 xy，乘 3.2 回缩到 2560×1440 得 xy_orig；落入 `uia_gt_rect` 记 `hit=True`（parse 失败记 parse_fail）。
>   3. 输出 `results/computer_use/m741_qwen3vl8b_sameinput_m740_screens.json` + MD：逐 trial `raw/xy/xy_orig/hit/gen_seconds`；按 app、按 target 汇总（每 target n=3 hit、targets_with_at_least_2_of_3_hits/21）与总 hit/63、hit_rate、parse_fail_n、load_seconds、gen_seconds_median；并列对照 M740 集成 live：严格 60/63、20/21 目标、operational 60/63、restored 63/63、guard 0（注明 Qwen 为静态单步零样本坐标点击、非 live 闭环；同输入 63 截图）。判定 `741-ok` = 工程完成（加载+63 张推理+汇总+JSON/MD）且对照数字完整；若本地加载/OOM/离线失败记 partial 并保留 M667/M676 边界；不宣称 10^10 已测。

## 1. 边界
- 离线 GPU 推理（0 训练/0 采集）；仅使用 M740 已保存截图与本地 Qwen 缓存；不改应用/GIMP/QGIS；不改任何 checkpoint；不宣称 10^10。

## 2. 判定
- **741-ok**：Qwen 4-bit 加载成功 + 63 张同输入截图推理完成 + 逐目标/逐应用/总 hit 对照 JSON/MD + check_status_numbers；**partial**：本地模型不可用/推理失败（记录错误与 M676 0/40 边界）。
