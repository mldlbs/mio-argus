# M344 结果：VS Code 隔离 Electron 输入→文件验证标定 **partial**（窗口渲染成功 std 22.12/1,214 色，但输入+Ctrl+S 后 scratch 文件未改变）

> 日期：2026-12-19　预注册：`M344_PREREG.md`（calibration-ok = render std≥5 且文件含 `M5V_OK`；partial = 渲染成功但文件未变；fail = 无窗口/文件缺失）
> 成本：**0 训练、0 采集**（~15s）；今日训练预算 **4.0/600 分钟**、采集 **0/2**。

---

## 1. 结果（隔离临时 profile `%TEMP%\m344_vscode_profile` / `m344_vscode_ext` + scratch 文件 `artifacts/computer_use/m5v/vscode_scratch/m344_note.txt`）

| 指标 | 值 |
|---|---|
| 基准文件内容 | `seed: M5V_BASE\n`（22 字节） |
| 窗口 | VS Code（隔离），click 点 [1280, 764]（窗口中心 50%/55%） |
| 渲染 | mean_gray **26.22**、std_gray **22.12**、量化颜色 **1,214** → render_ok=True |
| 输入动作 | 点击→`write("M5V_OK", interval=0.06)`→Ctrl+S；等 1.5s |
| 保存后文件 | 仍为 `seed: M5V_BASE\n`（**contains_token=False、changed=False**） |
| 清理 | remaining_pids=[] |
| **预注册判定** | **partial**（渲染成立、文件未改变） |

- **失败点**：文件未出现 `M5V_OK`；可能原因（未定位，待 M345 诊断）：首次启动 slow/欢迎或信任提示占用焦点、点击落在非编辑区（新版 VS Code 侧栏/聊天/空编辑器）、输入未进入文本编辑区或 Ctrl+S 被模态拦截。窗口本身渲染正常（std 22.12/1,214 色），隔离 profile 启动/清理成功。
- 0 训练/0 采集；仅改动 scratch 空测试文件（重置为种子）；未碰个人 profile/vault/网络/登录；QGIS pid 10408 未触碰；无残留进程。

## 2. 边界

- 仅一次尝试；未能确认像素输入是否进入编辑器；未证明可靠的文件写入路径。Electron 隔离候选仍未标定成功（第 1 次 partial）。

## 3. 下一步（`M345`：VS Code 隔离标定重试一次——延长等待/编辑器区域点击 + Ctrl+1 聚焦 + 显式换行移动光标）

- 写 M345 预注册（同 M344 协议，修正聚焦）：启动后等 **4.0s**（新增：若渲染 std<5 再等 2s）；点击窗口 **35% 宽/45% 高**（编辑文本区避开侧栏）；`pyautogui.hotkey('ctrl','1')` 聚焦编辑组 → `pyautogui.hotkey('ctrl','end')` → 输入 `\nM5V_OK` → 等 0.6s → Ctrl+S → 等 1.5s；读文件验证包含 `M5V_OK`；判定同 M344；若再次 partial/fail（第 2 次非 ok）则按计划不再重复同配置，转 Scribus/其他非地图候选（或换用 VS Code 打开命令面板之外的保存路径诊断）。
- 0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M344：VS Code 隔离 Electron 标定 partial（渲染 std 22.12/1,214 色成功；点击+输入 M5V_OK+Ctrl+S 后 scratch 文件未改变；cleanup ok）；0 训练/0 采集；下一步 M345 修正聚焦重试一次 |
