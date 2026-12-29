# M743 预注册（Qwen3-VL-8B-Instruct 4-bit NF4 同输入 1600×900 分辨率对照：M740 同 63 张 base 截图/21 目标；公平性控制，blocking-instrument；0 训练/0 采集）

> 日期：2026-12-30（M741 静态 800×450 Qwen 1/63、M742 live 800×450 Qwen 1/63、M740 394,720 参数小集成 live strict 60/63；为排除 800×450 下采样过度削弱 Qwen 8B 的公平性质疑，本步用 1600×900（2× 线分辨率、4× 像素）对同一批 63 张截图重跑 Qwen 静态零样本点击）
> 本轮（2026-12-30 06:08:53 起）距 last_run 2026-12-30T06:02:12 仅 6m41s <20min → 防抖动窗口，仅写预注册+脚本+state prep，不启动推理；M743 执行留待下一轮（≥20min）。
> - `experiments/computer_use/m743_qwen3vl8b_resolution_control.py`（0 训练/0 采集；离线 GPU 推理；不触碰桌面/应用；复用 M740 JSON + artifacts base 截图）：
>   1. 输入与 M741 完全相同：M740 JSON 的 63 条 trial 记录（`screenshot_base`、离线 `uia_gt_rect`/role）；6 应用 21 目标×3 trials。
>   2. 本地 Qwen3-VL-8B-Instruct 4-bit NF4 离线加载（同 M741/M676：`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4', bnb_4bit_compute_dtype=torch.float16)`, `device_map='cuda'`, `local_files_only=True`）；截图 resize **1600×900** bilinear（4× pixels of 800×450）；prompt：`Click the '<target>' <role>. The screenshot is 1600x900 pixels. Reply with only the pixel coordinates x,y.`；`max_new_tokens=12, do_sample=False`；解析前两整数，乘 `(2560/1600=1.6, 1440/900=1.6)` 回缩到 2560×1440 得 xy_orig；落入 `uia_gt_rect` 记 hit。
>   3. **OOM 降级**：若 1600×900 加载/生成 CUDA OOM，`torch.cuda.empty_cache()` 后整批降级 **1280×720**（1.6× 线分辨率、2.56× 像素；缩放 2.0,2.0）重跑 63 张并如实记录 `fallback_used=true` / actual input_resize；若 1280×720 也失败记 partial 并保留 M741/M742 边界。
>   4. 输出 `m743_qwen3vl8b_1600x900_sameinput.json` + MD：逐 trial raw/xy/xy_orig/hit/gen_seconds、per-app/per-target、总 hit/63、targets_met_2of3/21、parse_fail、load/gen/elapsed 秒、与 M741 800×450（1/63）和 M740 集成 live（60/63，20/21 目标）对照；判据 `743-ok` = 工程完成 63 张推理 + JSON/MD 对照；预计 ~4–8min 离线 GPU（若 OOM fallback 1280×720 可能略快）；10¹⁰ 仍本地不可用/离线 boundary 未测；不宣称 10¹⁰ 已测或 screenshot-only 通用 GUI 已解。

## 1. 边界
- 离线 GPU 推理（0 训练/0 采集）；仅 M740 已保存截图 + 本地 Qwen 缓存；不改应用/GIMP/QGIS/checkpoint；不宣称 10¹⁰。

## 2. 判定
- **743-ok**：1600×900（或 OOM 时 1280×720）63 张推理完成 + 逐目标/逐应用/总 hit 对照 JSON/MD + check_status_numbers；**partial**：本地模型/显存失败（记录错误与 M741/M742 边界）。
