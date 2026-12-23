# M506 预注册（Scribus 组合数据训练修复策略——原 30 任务 + 右侧 15 任务，同 best 配方；1 次训练；0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 3、cap null；本步 **0 采集**、1 次训练 run；墙钟 ≤90 分钟，预计 ~1 分钟）
> 背景：M505 采集了右侧 15 新任务（x_before 178–230，15 步 >203）；M502 诊断 M498 2 失败更像 x>203 域外外推。本步训练 127,009 参数 `PixelPolicyInkscapeXOnly`（single-head 像素策略）：合并原 `sprint3_scribus_v1`（30 任务；task%5==0 仍作原留出监控，训练其余 24 任务）与 `sprint4_scribus_right_v1`（15 任务，全部加入训练），同 M451 Scribus best 配方（dense 增广、AdamW wd0.1、lr 3e-4、bs64、400 epochs、seed0、cosine、clip5、loss 1000*MSE(x/400)）；目标边界扩展为 Scribus 合法区间 [12, 236]（原 M437 CATS x_max=216 会截断右侧目标，本步为右侧修复改为 236）；保存新检查点 `artifacts/computer_use/m5v/sprint4_scribus_right_v1/policy_scribus_right_v1_m506.pt`。
> `moves:` 主命题 P2 修复：合并右侧数据训练 127k Scribus 策略以修复 OOD x>203 外推失败（0 采集）。
> `expected_delta:` 写出 `results/computer_use/m506_scribus_right_train.json` + `M506_RESULTS.md`：训练秒/最终 loss/参数量 + 离线评估（原留出 6 任务 expanded pairs：x_MAE/exact/hit1/near/no-op；右侧 22 步 orig target 全部与 x_before>203 子集：x_MAE/exact/hit1）并与旧 best 检查点在同右侧步骤对照；**判定 506-train-ok = 新检查点保存且离线评估（原留出 + 右侧）写出**；0 采集；随后 M507 用同 M498 Scribus seed31 20 live 任务复测。
> `stop_rule:` 单次训练 ≤90 分钟；0 采集；仅本地；不下载模型；不改既有结果 JSON；临时文件 `artifacts/computer_use/m5v/`；中断保存部分 JSON。

## 1. 判定（锁定）
- **506-train-ok**：检查点保存 + 离线评估（原留出 + 右侧含 >203 子集）写入 JSON/MD；
- **partial**：部分完成；**fail**：训练/评估失败。

## 2. 边界
- 1 次训练 run（0 采集）；右侧任务全部作训练（非新留出）；原留出仍为 task%5==0；离线指标仅参考，最终看 M507 live 复测；不宣称修复成功直到 live。
