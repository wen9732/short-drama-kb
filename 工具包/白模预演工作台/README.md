# 独立工具包｜预演系统 V1.0 · 导演工作台 × Blender 5.2 开源白模预演（零月费平替 Higgsfield）

> **隔离定位：** 本目录归档独立支线 `工位/白模预演.md` 与「预演系统 V1.0 · 导演工作台」的全部本地工程源码与实战母版模板（零 API Key、零大体积视频二进制、100% 纯代码跨机可复原），与日常纯文生/静图 S+ 导演主线物理隔离，同时通过实时 API 真链直连 `short-drama-kb` 主库工具与原卡（绝不吃灰）。

## 目录清单

| 文件 / 路径 | 用途 | 恢复/部署目标位置 |
|---|---|---|
| `blender_addon/open_previs_studio/` | 开源 Blender 5.2 扩展插件 `Open-Previs Studio v1.1.0`（三面定向色人偶、双层波手持、机械臂 6 拍死停、BLACK GAP 黑屏留白、一键 1080p 24fps Playblast、Updream CLI 联动） | 复制至 `%APPDATA%\Blender Foundation\Blender\5.2\extensions\user_default\open_previs_studio\` 并在偏好设置启用 |
| `local_workbench/server.py` + `index.html` | **「预演系统 V1.0 · 导演工作台」**（纯 Python 标准库零依赖）：① **3D 白模 / 2D 平面站位图拖拽画板（P0-3）双模切换**；② **五流派物理隔离单选锁**（港片武侠 / 3A 史诗 v16 / 写实截拳道 / 写实咏春 / V2V 二次多机位重拍）；③ **真链直连主库**：直跑 `check_director_grade.py --mode full/melee/recov`、毫秒直检 `search_kb.py`、实时磁盘直读 6 张主库原卡、资产工坊直连《丑狐》引擎 6（C1–C4 色板＋双态反差）；④ `v1.4/v1.5` 反向词清洗与非常规招式三锚助手；⑤ B 站 CDN 防 403 代理 ＋ Updream 云端资产库绑定 ＋ 扣费前强制二次确认硬锁 | 复制至 `C:\Users\Administrator\Videos\OpenPrevis\workbench\`，运行 `python server.py` 访问 `http://127.0.0.1:8787` |
| `启动本地导演工作台.bat` | Windows 一键双击启动工作台脚本 | 放置于 `C:\Users\Administrator\Videos\OpenPrevis\` 或桌面快捷方式 |
| `实战母版示例_中国雨夜长廊30s武侠1v6/` | 实测验证通过的 30 秒武侠 1v6 全套模板（Blender 5.2 脚本 + 4 槽资产词 + **v2 港片武侠 S+ 97/100 终极母版 `wuxia_30s_master_prompt_v2_hk_wuxia.txt`**，含首句双电影对标、单顶斗笠锁与 65° 斜俯拍≥一剑间距防融合补丁） | 直接对照复用或按需裂变新题材 |

## 完整六阶段工业执行流（从创意到成片）

1. **阶段 1｜分诊定盘**：明确走通道 A/B/C/D/E；写死人数账本、空间纵深距离、6 段运镜/19 镜分镜表；
2. **阶段 2｜Blender 5.2 3D 预演 × AI 视觉自检**：建三面定向色代理块（`红前/黑背/绿侧`）与无遮挡通道 → 先渲 6 张 0 号相机自检图排查浮空/切头/遮挡 → 过关再导出 `1920×1080 · 24fps · MPEG-4` Playblast；
3. **阶段 3｜多模型资产设定图（`asset-director` 协同）**：按所长分工出图——场景空镜用 `midjourney v8.2`，写实人物特写与神兵微距用 `seedream-5.5`，强分栏/严格黑衣蒙面用 `b-3`（绘梦 NB3）避开豆包蒙面持刀风控；每张必附《外科剥离合同》；
4. **阶段 4｜导演工作台精锻 × 动作/表演裂变 × 双盲终审（`bug-auditor` 协同）**：融合 Adila 7 块硬结构（`ACTIVE REFERENCES / LOOK & CAMERA / RULES / ACTION TIMING / AUDIO / HOLD`）与我方 `fight-combat` v16 六拍力学/内力相变/情绪弧线，必过 `check_errors.py`（0 错 0 提醒）＋ `check_copy.py`（0 抄）；
5. **阶段 5｜本地可视化工作台全透明装填与强制确认**：在 `http://127.0.0.1:8787` 绑定 `@视频1`（免费上传）与 `@图片1–4`，选定视频模型（如 `happywan 720P 30s` / `sed2-5` / `sed2-5-flash`），**必须经用户亲手确认参数与费用后才发射**；
6. **阶段 6｜云端出片 × 抽帧验收 × 母版多画风复用**：成片自动下载并抽帧比对白模机位还原度；同一份 `.blend` 与 Playblast 母版仅换风格层即可帧级同步切写实 / 2.5D / `ONE PEN` 黑白水墨 / 积木定格。
