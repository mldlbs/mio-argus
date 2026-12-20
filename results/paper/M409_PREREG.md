# M409 预注册（第三非地图类别候选探针——Blender 3D：像素点击 + G/X/数字/Enter 变换 + .blend 外部校验；blocking-instrument；0 训练/0 采集）

> 日期：2026-12-21（今日训练 1.2/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：M5-V 已有两个非地图类别 live 各 30/30（Inkscape 矢量 30/30 + Scribus DTP 30/30 = 60/60，79 步）。本步探测第三非地图类别候选。原计划优先 draw.io，但检查 `C:\Program Files\draw.io` 为空（未安装可执行文件）；已确认本机安装 Blender 5.3（`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`）与 GIMP 3/FreeCAD/KiCad。本步用 Blender 做链路探针：headless 生成最小 `.blend`（1 个红色立方体 ProbeCube + 正交相机），GUI 打开、像素检测红块并点击中心、键盘 `G`→`X`→`5`→`Enter`、`Ctrl+S` 保存，headless 读取 `object.location.x` 外部校验。
> `moves:` M5-V 主场景多样性：探测第三非地图类别（Blender 3D 创作）的可验证像素动作→文档外部校验链路。
> `expected_delta:` 写 `artifacts/computer_use/m5v/blender_scratch/m409_gen.py` 并用 `blender.exe -b -P` 生成 `m409_probe.blend`（`read_factory_settings(use_empty=True)`；`primitive_cube_add(size=1.0, location=(0,0,0))` 命名 ProbeCube；材质红色（Base Color/Emission/Viewport diffuse_color 均 R≈0.9,G≈0.05,B≈0.05）；正交相机 ProbeCam 位于 (0,-6,0) 朝 +Y、ortho_scale=4.0；保存）；校验初始 location.x=0；最小化 QGIS（按标题）；启动 `blender.exe m409_probe.blend`；枚举本次 pid+后代可见窗口，等待主窗（Blender 类窗口）出现；若 splash/欢迎层：置前后按 Esc；置前主窗（`focus_window_no_restore` 或标题栏点击）记录 fg_ok；等待渲染（最多 20s，截图 std/颜色）；探针截图仅存 `blender_scratch/m409_probe.png`（不入数据集）；**像素检测红色连通域**（R≥150、R−G≥60、R−B≥60；area≥5,000）；点击红域中心 → 等待 0.4s → 键盘 `g`、`x`、`5`、`enter`（各 0.15s 间隔）→ 等待 0.5s → `Ctrl+S` 等 1.2s；清理本次 pid+子进程；headless 运行 `blender.exe -b m409_probe.blend --python-expr` 读取 ProbeCube.location.x（期望 5.0，记录实际 delta）与文件 sha 变化；恢复 QGIS 并 bridge 核对 canonical；**probe-ok = GUI 窗口渲染 + 红域像素可检测（area≥5,000）+ 键盘变换后 .blend 外部校验 location.x 增加 >0（期望 5.0）+ 无残留 pid + QGIS canonical；partial = 打开/渲染但红域检测或变换/外部校验未成立；fail = 无法打开/清理失败**；0 训练/0 采集；保存 `M409_RESULTS.md`+JSON。
> `stop_rule:` 一次探针 ≤10 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/blender_scratch/` 临时 .blend/.py/探针截图及本次启动 Blender pid；只操作本次启动窗口；不登录/不联网/不碰用户文件与配置；仅终止本次 pid+子进程；恢复 QGIS canonical；失败记录 blocker 并下一步转 GIMP/FreeCAD/KiCad 候选；不重训 Florence。

## 1. 判定（锁定）
- **probe-ok**：GUI 渲染 + 红域 area≥5,000 + 键盘变换后 headless 读取 location.x 增加 >0 + 无残留 + QGIS canonical；
- **partial**：打开/渲染但红域检测或变换/外部校验未成立；
- **fail**：无法打开/清理失败。

## 2. 边界
- 仅探针（blocking-instrument）；0 训练/0 采集；不宣称 Blender 任务/数据成立；不重训 Florence。
