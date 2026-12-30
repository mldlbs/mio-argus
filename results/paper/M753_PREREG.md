# M753 预注册（H' capstone v2.0 最终文档收口：M746–M752 证据链 + 最终主结果 M749 + 诚实边界；docs-only，0 训练/0 采集/0 live）

> 日期：2026-12-30（M752 完成后；状态 next_action = M753；当前运行距 last_run 2026-12-30T14:39:05 <20min，防抖动窗口仅做只读检查/文档整理。M753 本身为 docs-only consolidation，不启动训练/采集/live eval）
> 背景：M749 路由集成 v10 为最终最佳完整结果（22/23 目标、66/69 严格、operational 66/69、restored 69/69、guard 0、nonown 0、infer 0.97–3.48s median 2.95s、1478.1s）；M750–M752 最小 6 模型效率路由三次尝试（infer median 1.23/0.93/1.08s 均 ≤1.3，M751/M752 目标 22/23）均未同时满足 restored≥68 联合判据（69/66/67）→ 按 §5 停止最小路由 live 重试，保留 partial 证据，M749 为主证据；10^10 本地不可用/离线 boundary 未测。

## 1. 要更新的命名文件（仅文档/状态）
- `results/paper/H_PRIME_CAPSTONE_20261230.md`（v2.0：更新最终主结果 M749、M746–M752 证据链、Qwen 8B 公平对照、参数/存储/延迟诚实比例、10^10 离线 boundary、安全/清理、已知边界、声明/不声明、证据索引）
- `results/paper/GOAL_MILESTONES.md`（追加 v3.170 M753 条）
- `results/paper/M5_REAL_GUI_REPORT.md`（追加 v3.197 M753 条）
- `results/paper/M486_CLAIM_GAP_ANALYSIS.md`（追加 M753 条）
- `results/paper/M753_PREREG.md`（本预注册）
- `results/paper/AUTONOMY_STATE.json`（version 1010→1011，attempts/attention/goal_metrics/next_action/blockers 更新；预算不变：2026-12-30 train 0/600min、collect 0）

## 2. 判据
- **753-ok**：capstone 明确记录 **M749** 为最终最佳完整 live 结果（22/23 目标=95.65%、66/69 严格=95.65%、operational 66/69、restored 69/69=100%、guard 0、nonown 0、infer median 2.95s、1478.1s，0 训练/0 采集），并完整列出 M746（6 模型 21/23 目标 63/69 严格 66/69 restored）、M747（路由 v8 22/23 目标 66/69 严格 66/69 restored）、M748（路由 v9 partial 20/23 目标 57/69 严格 60/69 restored）、M750（最小路由 v11 partial 21/23 目标 63/69 严格 64/69 op 69/69 restored median 1.23s）、M751（v12 partial 22/23 目标 63/69 严格 66/69 restored median 0.93s）、M752（v13 partial 22/23 目标 64/69 严格 67/69 restored median 1.08s errors 0）及最小路由 §5 三连败停止结论；写明 Qwen3-VL-8B-Instruct 4-bit 同 63 截图/21 目标 800×450 静态/live 1/63（0/21 目标）与 1600×900 静态/live 6/63（9.52%，2/21 目标），以及 M740 同批 60/63（20/21）公平对照；写明参数/存储/延迟精确比例（6 冻结 checkpoint union 1,184,160 ≤10⁸、2 模型分支 394,720；~6,750×/20,300× 参数 vs 8B；checkpoint ~4.78MB vs Qwen 缓存 17.55GB ≈3,670×；live 延迟 2 模型分支约 3.4–4× 快于 Qwen 1600×900 3.61s，M749 全 trial median 2.95s 约 1.2×，M751 最小路由 median 0.93s 约 3.9× 但 partial；不宣称 live GUI 1/100；历史 M4 synthetic ~1/112 独立）；明确 10^10 本地不可用/离线 boundary 未测、不宣称 screenshot-only 通用 GUI 已解；保留 M735 安全事件、client-area 护栏、own 清理核对、Sumatra 打印 0/3 strict/restored 3/3 边界、Impress 拼写 side-effect 排除、generic feedback 语义盲区、环境瞬态与 M752 稳健性修正；GOAL/report/M486/state 同步；`python experiments/paper/check_status_numbers.py` 通过；`git diff --cached --check` clean；仅 add 上述命名文件；commit + push 成功，unpushed=0。
- **partial/fail**：任一文件未同步、数字矛盾、过度声明（10^10 已测/通用 GUI 已解/live 1/100 延迟/参数统一 20,000×）、修改既有结果 JSON、启动训练/采集/live、check_status_numbers 失败或 push 失败 → 记录并修复/降级；不得进入新实验。

## 3. 边界
- 仅 docs/state 更新；0 训练/0 采集/0 live eval；不修改任何既有 result JSON/MD 数字；不重复最小路由 live 重试（§5 已停止）；不触碰 GIMP/QGIS/explorer；不修改凭证/系统设置；不删除用户数据。
- 诚实分层：M749 为最终最佳完整结果；M740 为 2 模型基线；M750–M752 为 partial 效率证据/blocker；10^10 为未测 boundary；Qwen 8B 仅为可测的本地 8B 公平对照，不是 10^10 替代。
