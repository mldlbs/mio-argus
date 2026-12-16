# M222 预注册：修复 M217 fanout 图像完整性（替换两张黑图 + 1536×864 副本），保持 **175 行完全同集**

> 日期：2026-12-17（今日训练预算 0/600 分钟；采集 0/2；本步 0 训练；计划 1 次采集会话）
> 背景：`M221` 失败并发现 M217 fanout 的 `shots/menubar.png`、`shots/main.png` 全黑（10,811 bytes，mean/std=0），导致 8B 基线作废；其余 12 张 `menu_XX.png` 有效（mean≈245.9, std≈28）。当前 live QGIS 3.44.15（PID 18700，Untitled Project，bridge ok）截屏实测有效（pyautogui/ImageGrab mean≈245.7, std≈28.3）。
> 本步只做**仪器修复**：用当前 live QGIS 主界面有效截屏替换两张黑图，复用 12 张已验证的菜单截图，在新目录 `fanout_v2/<ts>/` 生成**与 M217 完全相同的 175 行/14 图/同一指令/同一目标矩形**数据集（仅 `screenshot` 路径重映射到 v2，新增 `screenshot_1536` 与 `rect_1536`），并保存 1536×864 下采样副本（为下一步 8B 推理 ~3–4s/行做速度准备）；不跑 8B。
> `moves:` M5 blocking-instrument 修复：M221 因 2/14 图像全黑 + 2560×1440 8B 推理 ~39s/行失败；有效像素 + 1536×864 是同集 10¹⁰ 对照的前置条件。
> `expected_delta:` 产出 `fanout_v2`：**14/14 图像非黑有效**（mean>1、std>1、非全白），**175/175 行与 M217 行集合完全一致**（id/instruction/action/params/screen/meta.rect 全等），14/14 张 1536×864 副本有效，v2 路径与所有旧数据路径交集 0；不缩小集、不改标签/矩形。
> `stop_rule:` 1 次采集会话（今日 0/2→1/2），≤30 分钟；仅捕获当前主界面（Esc/close_dialogs 后、不改 QGIS 状态）；截图连续 10 次校验失败或行集合不一致则 fail/记录 blocker，不碰 8B、不缩小集；0 训练、不重训 Florence。

## 1. 修复步骤（锁定）

1. 关闭 dialogs / Esc / 聚焦 QGIS 主窗口，等待 0.8s；
2. 当前主界面截屏（`ImageGrab.grab(all_screens=False)`，2560×1440），校验 `mean>1、std>1、mean<254、非背景像素比例>0.002`；最多重试 10 次（间隔 0.5s），失败则用 pyautogui 再试 5 次；通过后保存为 v2 `shots/menubar.png` 与 `shots/main.png`（同一有效主界面截屏的副本）；
3. 复制旧 fanout 12 张 `menu_XX.png` 到 v2 `shots/`，逐张校验同上；
4. 复制旧 `demo.json` 175 行：保持 id/instruction/action/params/screen/meta.rect 原样，仅把 `screenshot` 路径映射到 v2 对应 `shots/<basename>`；追加 `screenshot_1536`（v2 `shots_1536/<basename>`）与 `rect_1536 = [x*0.6, y*0.6, ...]`（`meta.rect` 是屏幕 xyxy，1536/2560=0.6，864/1440=0.6）；
5. 生成所有 14 张 1536×864 副本（LANCZOS）并校验有效；写 `v2_manifest.json`（源/时间/每图均值标准差/行集合一致性/路径重叠/像素重复说明）。

## 2. 判据（锁定）

| 结果 | 判定 |
|---|---|
| 14/14 图像有效 + 175/175 行与 M217 完全一致 + 14/14 1536 副本有效 + v2 路径与旧数据路径交集 0 | **pass**：`fanout_v2` 冻结为 M223 8B 同集对照集 |
| 任一图像仍黑/无效、行集合不一致、或截图失败 | **fail**：记录 blocker，不跑 8B，不缩小集；可下一轮整轮重采（≤1 次会话） |

## 3. 诚实边界

- 12/14 张 menu_XX 与 M217 是**同一来源像素副本**（不是新视觉场景）；2/14（menubar/main）为新捕获有效主界面；因此 v2 是 M217 的**修复版同集**，适合与 M218 97.71% 对照，不主张新覆盖；
- 此步仅 1 次当前主界面抓屏（计入今日 1 次采集会话，保守记账）；不改 QGIS 数据/文件；
- 1536×864 缩放可能使小控件/文字像素变小；M223 需记录 1536 口径下 8B 结果并说明与 2560 口径的差异；
- 0 训练、无 Florence；不对外作跨软件/泛化主张。
