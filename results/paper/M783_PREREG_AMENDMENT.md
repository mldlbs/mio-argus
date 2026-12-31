# M783 预注册修正（M782 降级采集后的数据 split / 评估实例数修订；在 M783 训练前写入；docs/offline 0 训练/0 采集/0 live）

> 日期：2026-12-31（M782 `782-capture-ok` canonical attempt3 degraded scope 后、M783 执行前；依据 M781_PREREG §3；本修正仅调整数据 split 与评估实例计数，其余配方/判据不变）
> 原因：M782 三次采集会话后按 §5 停采降级，canonical attempt3 有 **40 唯一屏**（Settings 15 分类 + 本地搜索 + menu-open），其中 **23 Alt 菜单屏**（全部含 7 菜单栏标签精确 rect）与 **17 非 Alt 屏**；about:addons 未捕获（deviated）。原 M781_PREREG §3 的 "train ≥20 行/标签 + eval ≥10 行/标签" 需要 ≥30 Alt 屏，现仅有 23 Alt 屏，无法同时满足 menu 标签 train≥20 且 eval≥10。故在训练前显式修订 split 与 eval 实例数，避免事后调参/改判据。

## 修订内容（M783 必须按此执行）
1. **数据**：仅用 M782 canonical 40 屏（`m782_firefox_capture.json` 中 40 条 screens，截图均存在；attempt1/2 partial 屏不入训练/评估）；独立词表 `m782_firefox_vocab.json` V_ff=12（7 菜单栏标签 + 5 可见 chrome 控件）；模型 `GuiGroundV5(12)` = 188,588 params ≤10⁸；配方不变（EPOCHS=70、BATCH=32、Adam LR=1e-3、SEED=0、POS_W=20、MAX_TRAIN_ANN_PER_EP=1400、mild aug、BCEWithLogits、edge padding MAX_PAD=64、rare-label oversample 每标签每 epoch 至少 15、每 epoch crops ≤400 断言；单 GPU 训练预计 3–6min ≤90min；训练前 `nightly_audit.py --fast` exit 0 crop_fit/label_health PASS；预算闸门）。
2. **确定性分层 split（路径无交集）**：
   - Alt 菜单屏按 capture seq 排序：偶数索引 (0,2,4,…,22) 共 **12 屏 → eval**；奇数索引 (1,3,5,…,21) 共 **11 屏 → train**；
   - 非 Alt 屏按 capture seq 排序：首屏 → eval（1 屏）；其余 16 屏 → train；
   - 结果：**eval = 13 屏（12 Alt + 1 非 Alt）；train = 27 屏（11 Alt + 16 非 Alt）**；split 写入 M783 JSON，断言 train/eval 截图路径无交集。
   - 菜单栏 7 标签 clean rows：eval 12 屏 ×7 = **84 实例/标签 12 行**；train 11 屏 ×7 = **77 行（每标签 11 行）**；chrome 5 标签：eval 13 行 / train 27 行（每标签）。菜单标签 train 11 行靠 rare-label oversample≥15 补齐（每 epoch 7×15=105 menu crops + 5×27=135 chrome crops =240 crops/epoch ≤400）。
3. **离线评估判据（修订实例数）**：sliding raw_max stride128×96 cell4px 512×288 + Firefox mask `[0,0,2560,1400]`（M782 窗口 rect）；**菜单栏 7 标签 fresh eval 整体 top1 ≥80.0%** over **84 实例**（12 eval Alt 屏 ×7）→ **需 ≥68/84**（ceil(0.8×84)=68）；每标签 hits/n 诊断目标 ≥70% 仅报告；chrome 5 标签诊断报告不强制；cleanup/0 采集/0 live/desktop-free/audit PASS/JSON/MD/check_status_numbers/命名 commit+push 保持。`783-ok` 需全部通过；partial → 不进入 M784 live，按 §5 换路/降级（不盲目重复同配方；可回退候选 (b) NPP 5-step 另行预注册）。
4. **边界**：degraded scope 无 about:addons 屏；Firefox 仍 in-domain 定向专家路线（非 held-out 泛化证明）；10¹⁰ 离线未测/广义 H' 未证明/screenshot-only 通用 GUI 未解/无 1/100 live 延迟主张/未重跑 Qwen；M758/M768/M765/M767/M771/M773/M776/M779/M780/v3.4 保留；本轮 0 训练/0 采集/0 live/桌面未触碰；预算今日 2026-12-31 train_runs_today=1、train_minutes_today=1.95（cap600）、collect_sessions_today=3（cap unlimited）、live_sessions_today=8。
