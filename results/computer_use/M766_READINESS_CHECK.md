# M766 就绪健康检查（只读等待窗口；0 训练/0 采集/0 live/桌面未触碰；今日 §7.1 训练上限仍生效，M766 保持排队）

> 日期：2026-12-30 23:39（M768 条件预注册 prep 后，状态 next_action = M766；运行开始 23:38:50 距 last_run 2026-12-30T23:10:45 = 28m05s ≥20min；但今日 2026-12-30 train_runs_today=3/10.46min 已达 §7.1「当日训练≥3次 或 累计≥90min」上限 → **禁止训练**；按 M766 stop_rule 只做只读检查/健康检查/文档，保持 M766 排队，等待日期进入新训练日/预算重置）
> 本轮 0 训练/0 采集/0 live/桌面未触碰；未修改旧结果/checkpoint/vocab80；未启动桌面或任何 app。

## 1. 只读健康检查结果（全部通过）
| 检查项 | 结果 |
|---|---|
| 时间/防抖动 | 23:38:50 vs last_run 23:10:45 = 28m05s ≥20min（但预算 cap 仍禁止训练） |
| 预算 | budget date=2026-12-30，train_runs_today=3，train_minutes_today=10.46，collect_sessions_today=4（cap unlimited）；今日不再训练 |
| M765 预注册/脚本 | `results/paper/M765_PREREG.md`（10,935 bytes）、`experiments/computer_use/m765_npp_expert_v2.py`（35,885 bytes）存在 |
| M767/M768 条件预注册 | `results/paper/M767_PREREG.md`（8,424 bytes）、`results/paper/M768_PREREG.md`（8,630 bytes）存在（均需前置 gate） |
| M766 preflight 证据 | `results/computer_use/M766_PREFLIGHT.md`（6,869 bytes）、`results/computer_use/m766_eval_smoke.json`（1,431 bytes）存在 |
| M766 产物应尚未生成 | `policy_gui_ground_m765_npp_v2.pt` 不存在；`m765_npp_crop_v2.json` 不存在；`M765_RESULTS.md` 不存在（确认本轮未训练/未写结果） |
| GPU/进程 | `torch.cuda.is_available()=True`；GPU 显存 947 MiB / 12288 MiB；无相关 python 训练/采集/评测进程（related_python_processes=[]） |
| 状态文档一致性 | `python experiments/paper/check_status_numbers.py` → `OK: 19 numbers and every cited file verified`；`git rev-list --count origin/master..HEAD` = 0（unpushed=0） |

## 2. 下一轮（新训练日/预算重置）M766 执行顺序（已就绪；不得在 2026-12-30 训练）
1. 读 state + 当前日期；若仍是 2026-12-30 且 runs≥3 或 minutes≥90 → 继续禁止训练、只读/健康/文档等待；若日期已变为新一天（或预算重置为 train_runs_today=0 / train_minutes_today=0）→ 预算硬门通过；脚本正常模式内置 guard 也会在今日 cap 下拒绝（exit 1）。
2. 确认无其他训练/采集进程；桌面不需要（needs_desktop=false）。
3. 运行 `python experiments/paper/nightly_audit.py --fast`，要求 `crop_fit` PASS + `label_health` PASS，记录时间作为 `--audit-note`。
4. 执行 `python -u experiments/computer_use/m765_npp_expert_v2.py --split auto --audit-note "crop_fit PASS, label_health PASS (<time>)"`（1 GPU train run ≤90min，预计 3–6min；0 采集/0 live/桌面无关；fresh split 44 屏/288 cleaned rows；eval-only M764 40 屏/264 pairs；V_task=12；188,588 params；70ep/batch32/lr1e-3/seed0/pos20/max1400/rare oversample≥15/epoch/mild aug/BCE；edge padding max64；mask [2,0,2558,1390]）。
5. 产出 checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m765_npp_v2.pt`、`results/computer_use/m765_npp_crop_v2.json`、`results/computer_use/M765_RESULTS.md`；按 `765-ok` 判据（train_seconds≤5400、params 188,588≤10⁸、0 采集/0 live/desktop untouched、audit PASS、key menu overall top1≥80%（fresh 240/fallback 78）且 Replace All≥2/3（fresh 4 屏需≥3/4；fallback 2 屏需 2/2））判定；更新 GOAL/report/M486/state（新训练日预算 date 重置、train_runs=1、train_minutes 记录、collect 0/live 0）；`check_status_numbers` + 命名 commit/push。
6. 若 `765-ok` → 按 `M767_PREREG.md` 写/py_compile `m767_npp_live_suite_guarded.py` 后在桌面可用时执行 M767 NPP live（仅 own NPP/temp doc；5 可逆菜单×3=15 trials；判据 targets≥4/5、strict≥13/15、restored≥14/15、pred_in_client 15/15）；若 partial/negative → **不 live**，记 partial，按 §5 换路/降级（不盲目重复同配方）；M758 主结果/路线不变；10¹⁰ 离线 boundary 不变。

## 3. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | M766 readiness health check（只读等待窗口；0 训练/0 采集/0 live/桌面未触碰）：全部前置文件存在、M766 产物尚未生成、CUDA 可用、无相关进程、check_status_numbers OK、unpushed=0；今日 train_runs=3 上限仍生效，M766 保持排队等新训练日/预算重置；M767/M768 条件预注册已备 |
