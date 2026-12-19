#!/usr/bin/env python3
"""统一知识库轻量检索与定点切片工具（v4.0 多智能体协同检索接口）。

解决「255 万字范例库 + 100 万字技能库 + 64 条错误库日常休眠」问题，供主控编导总监
与三大子级智能体（case-scout / bug-auditor / asset-director）毫秒级精准抽精，零盲扫。

常用命令：
  # 1. 按赛道预设一键调出推荐案例、必查技法卡与高危 Bug 清单（如输入“打斗”自动触发）
  python tools/search_kb.py --preset fight "王者之剑 3A 写实CG 雷电 巨镰 一镜到底"
  python tools/search_kb.py --preset emotion "分手 隐忍 哭戏"
  python tools/search_kb.py --preset tvc "人像 逆光 珠宝"
  python tools/search_kb.py --preset anime "毛毡 定格 拟人"
  python tools/search_kb.py --preset drama "悬疑 科幻 续接"
  python tools/search_kb.py --preset image "四宫格 废墟 伪透视"
  python tools/search_kb.py --preset audio "低频 雷暴 配乐"

  # 2. 按模块检索关键词
  python tools/search_kb.py --mode cases "一镜到底 动量 雷电 剑雨"
  python tools/search_kb.py --mode skills "甩镜 倒塌 惯性 占屏"
  python tools/search_kb.py --mode bugs "对拼 咬合 倒塌 静态对峙"
  python tools/search_kb.py --mode all "3A 动作 长镜头 毁灭"

  # 3. 定点切片：只抽出某份范例的第 N 条，或错误库的 错NN（绝不吞整本几十万字原稿）
  python tools/search_kb.py --slice 范例/动作-打斗/10_木元素术士召唤古木巨兽_一镜到底动量CG.md --item 1
  python tools/search_kb.py --slice 工位/_共用/错误库.md --item 错64

  # 4. 自检（由 tools/check_kb.py 联动校验）
  python tools/search_kb.py --selftest
"""
import argparse
import glob
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES_DIR = os.path.join(ROOT, "范例")
SKILLS_DIR = os.path.join(ROOT, ".claude", "skills")
BUG_FILE = os.path.join(ROOT, "工位", "_共用", "错误库.md")
QUICK_BUG_FILE = os.path.join(ROOT, "工位", "_共用", "错误速查.md")
VISUAL_INDEX = os.path.join(ROOT, "原始素材", "art-image", "索引.md")

# 赛道预设配置：输入题材直接映射对应案例索引、核心技法卡与必查 Bug 范围（严守三轨隔离）
PRESETS = {
    "fight": {
        "aliases": ("fight", "打斗", "动作", "战斗", "cg打斗", "追逐", "斗法", "御剑", "巨物", "无双", "割草", "国漫", "水墨", "纳米", "丝线", "气场", "闪帧", "冲击帧", "三色冲击帧", "硬切", "雾山", "符文", "文雅", "宗师", "技能轨迹", "轨迹", "追逐割草", "绝杀", "绝杀闭环", "朴实档", "奇观档", "蹬空爆步", "零过渡", "残骸", "v16", "全量引擎", "第一视角", "第二视角", "第三视角", "情绪打斗", "表情", "身高对比图", "敌我朝向", "电影对标", "影视对标", "对标", "杀戮都市", "火影忍者", "鬼泣", "截拳道", "咏春", "写实格斗", "街头肉搏", "反手拳", "多机位重拍", "recov"),
        "title": "打斗 / 3A动作 / 史诗打斗v16全量核心 / 无双割草 / 雾山硬切 / 巨物赛道",
        "track": "视频执行线（exec-seedance25 + fight-combat v16全量引擎）",
        "case_indexes": [
            "范例/动作-打斗/索引.md",
            "范例/国风修仙/索引.md",
            "范例/科幻悬疑/索引.md",
            "范例/镜头-转场/索引.md",
        ],
        "skill_refs": [
            ".claude/skills/fight-combat/references/史诗打斗v16全量核心引擎.md",
            ".claude/skills/exec-seedance25/references/影视对标锚点与双档骨架法.md",
            ".claude/skills/exec-seedance25/references/V2V二次多机位覆盖与平面站位工程.md",
            ".claude/skills/fight-combat/SKILL.md",
            ".claude/skills/fight-combat/references/3A动作导演实战操控手册.md",
            ".claude/skills/fight-combat/references/打斗审核.md",
            ".claude/skills/fight-combat/references/高能写法-实拍与CG.md",
            ".claude/skills/fight-combat/references/高能写法-动画与仙侠.md",
            ".claude/skills/fight-combat/references/无双割草与高燃风格化技法.md",
            ".claude/skills/fight-combat/references/国漫七系特效视觉内核库.md",
            ".claude/skills/fight-combat/references/武学流派与兵器招式库.md",
            ".claude/skills/fight-combat/references/写实近战截拳道与咏春独立插件卡.md",
            ".claude/skills/fight-combat/references/连招突进与攻防技法库.md",
            ".claude/skills/fight-combat/references/受力破坏与特效.md",
            ".claude/skills/fight-combat/references/多人调度与近战拆招.md",
            ".claude/skills/fight-combat/references/动作语言.md",
            ".claude/skills/fight-combat/references/角色设定与身体动力学.md",
            ".claude/skills/fight-combat/references/裂变法.md",
            ".claude/skills/cam-shot/references/空间与调度.md",
            ".claude/skills/cam-shot/references/叙事运镜机制.md",
            ".claude/skills/cam-shot/references/实战运镜指令与裂变库.md",
            ".claude/skills/cam-shot/references/非真人与顶级CG全局视觉定调库.md",
            ".claude/skills/cam-transitions/references/导演实战转场进阶句式库.md",
            ".claude/skills/cam-transitions/references/情绪音效与声音桥设计库.md",
        ],
        "bug_ids": [
            "错67", "错66", "错65", "错64", "错33", "错30", "错29", "错31", "错32", "错34",
            "错44", "错45", "错46", "错47", "错53", "错54", "错55", "错56",
        ],
        "extra_audit": ".claude/skills/fight-combat/references/打斗审核.md",
    },
    "emotion": {
        "aliases": ("emotion", "情绪", "情感", "哭戏", "分手", "对峙", "克制", "爆发", "真人情绪", "短剧视感", "强视感", "权力对峙", "侧45度", "反规则", "群像", "空间限位"),
        "title": "真人情绪表演 / 剧情对峙赛道",
        "track": "视频执行线（exec-seedance25 + perf-restrained/explosive）",
        "case_indexes": [
            "范例/真人情绪表演/索引.md",
            "范例/TVC/索引.md",
        ],
        "skill_refs": [
            ".claude/skills/exec-seedance25/references/影视对标锚点与双档骨架法.md",
            ".claude/skills/exec-seedance25/references/V2V二次多机位覆盖与平面站位工程.md",
            ".claude/skills/perf-restrained/SKILL.md",
            ".claude/skills/perf-restrained/references/Tigran五阶表演调度与活眼任务卡.md",
            ".claude/skills/perf-explosive/SKILL.md",
            ".claude/skills/genre-korean-noir/SKILL.md",
            ".claude/skills/cam-director/references/导演库总表.md",
            ".claude/skills/cam-shot/SKILL.md",
            ".claude/skills/cam-shot/references/情绪节奏卡点与反平淡接口.md",
            ".claude/skills/cam-shot/references/情境化全局影调与器材美学库.md",
            ".claude/skills/cam-shot/references/空间与调度.md",
            ".claude/skills/cam-shot/references/镜头配方.md",
            ".claude/skills/cam-shot/references/叙事运镜机制.md",
            ".claude/skills/cam-shot/references/摄影机状态与连贯.md",
            ".claude/skills/cam-transitions/references/转场全集.md",
            ".claude/skills/cam-transitions/references/导演实战转场进阶句式库.md",
            ".claude/skills/cam-transitions/references/情绪音效与声音桥设计库.md",
            ".claude/skills/exec-seedance25/references/常规标杆补充示范集.md",
            ".claude/skills/exec-seedance25/references/经典标杆修订示范集.md",
        ],
        "bug_ids": [
            "错65", "错15", "错16", "错17", "错18", "错19", "错20", "错22", "错25",
            "错35", "错36", "错38", "错46", "错48", "错49", "错51", "错52", "错57",
        ],
        "extra_audit": None,
    },
    "tvc": {
        "aliases": ("tvc", "广告", "质感片", "唯美", "人像", "珠宝", "旅拍", "mv", "商业"),
        "title": "TVC 广告 / 唯美氛围人像 / 质感意象赛道",
        "track": "视频执行线（exec-seedance25 + 分镜式写法）",
        "case_indexes": [
            "范例/TVC/索引.md",
            "范例/镜头-转场/索引.md",
        ],
        "skill_refs": [
            ".claude/skills/exec-seedance25/references/分镜式写法.md",
            ".claude/skills/cam-director/references/导演库总表.md",
            ".claude/skills/cam-shot/SKILL.md",
            ".claude/skills/cam-shot/references/情境化全局影调与器材美学库.md",
            ".claude/skills/cam-shot/references/空间与调度.md",
            ".claude/skills/cam-shot/references/镜头配方.md",
            ".claude/skills/cam-shot/references/叙事运镜机制.md",
            ".claude/skills/cam-shot/references/实战运镜指令与裂变库.md",
            ".claude/skills/cam-transitions/references/切点速查.md",
            ".claude/skills/cam-transitions/references/转场全集.md",
            ".claude/skills/cam-transitions/references/导演实战转场进阶句式库.md",
            ".claude/skills/cam-transitions/references/情绪音效与声音桥设计库.md",
        ],
        "bug_ids": ["错65", "错20", "错37", "错42", "错57", "错58", "错59", "错60", "错61", "错62", "错63"],
        "extra_audit": None,
    },
    "anime": {
        "aliases": ("anime", "动画", "动漫", "拟人", "拟人动物", "毛毡", "定格", "混媒", "卡通"),
        "title": "CG 3D/2D / 混媒 / 定格动画与拟人 IP 独立赛道",
        "track": "独立动画线（exec-cg-animation，与真人短剧物理隔离）",
        "case_indexes": [
            "范例/3D-2D动漫短剧/索引.md",
        ],
        "skill_refs": [
            ".claude/skills/exec-cg-animation/SKILL.md",
            ".claude/skills/exec-cg-animation/references/拟人动物与非人IP视频表情动作系统.md",
            ".claude/skills/exec-cg-animation/references/动画虚拟摄影运镜与高阶转场库.md",
            ".claude/skills/exec-cg-animation/references/动漫短剧常见Bug推导与防翻车手册.md",
            ".claude/skills/cam-shot/references/情绪节奏卡点与反平淡接口.md",
            ".claude/skills/cam-shot/references/非真人与顶级CG全局视觉定调库.md",
        ],
        "bug_ids": ["错65", "错20", "错46", "错60", "错63"],
        "extra_audit": ".claude/skills/exec-cg-animation/references/动漫短剧常见Bug推导与防翻车手册.md",
    },
    "drama": {
        "aliases": ("drama", "短剧", "连载", "科幻", "悬疑", "国风", "修仙", "怪兽", "末日", "短剧视感", "强视感", "激进机位", "侧45度", "空间限位", "群像", "反规则", "软化预算", "手持", "转场", "转场裂变", "遮挡换人", "换装转场", "旋转跨年代", "微观跳实景", "防融化", "eyetrace", "构图裂变", "运镜裂变", "视差", "短边窒息", "镜内重构", "防漂移", "电影对标", "影视对标", "对标", "极简对标", "怪奇物语", "低俗小说", "绯闻女孩", "死侍"),
        "title": "连载短剧 / 科幻悬疑 / 国风修仙赛道",
        "track": "视频执行线（exec-seedance25）",
        "case_indexes": [
            "范例/短剧/索引.md",
            "范例/科幻悬疑/索引.md",
            "范例/国风修仙/索引.md",
        ],
        "skill_refs": [
            ".claude/skills/exec-seedance25/SKILL.md",
            ".claude/skills/exec-seedance25/references/影视对标锚点与双档骨架法.md",
            ".claude/skills/exec-seedance25/references/V2V二次多机位覆盖与平面站位工程.md",
            ".claude/skills/exec-seedance25/references/剧本转分镜通用路线.md",
            ".claude/skills/exec-seedance25/references/通用写法工作流与示范.md",
            ".claude/skills/exec-seedance25/references/经典标杆修订示范集.md",
            ".claude/skills/exec-seedance25/references/导演语法.md",
            ".claude/skills/cam-director/references/导演库总表.md",
            ".claude/skills/cam-shot/SKILL.md",
            ".claude/skills/cam-shot/references/情绪节奏卡点与反平淡接口.md",
            ".claude/skills/cam-shot/references/空间与调度.md",
            ".claude/skills/cam-shot/references/镜头配方.md",
            ".claude/skills/cam-shot/references/叙事运镜机制.md",
            ".claude/skills/cam-shot/references/实战运镜指令与裂变库.md",
            ".claude/skills/cam-shot/references/摄影机状态与连贯.md",
            ".claude/skills/cam-shot/references/情境化全局影调与器材美学库.md",
            ".claude/skills/cam-transitions/SKILL.md",
            ".claude/skills/cam-transitions/references/切点速查.md",
            ".claude/skills/cam-transitions/references/转场全集.md",
            ".claude/skills/cam-transitions/references/导演实战转场进阶句式库.md",
            ".claude/skills/cam-transitions/references/情绪音效与声音桥设计库.md",
        ],
        "bug_ids": ["错65", "错15", "错20", "错24", "错27", "错39", "错43", "错45", "错57", "错60", "错63"],
        "extra_audit": None,
    },
    "image": {
        "aliases": ("image", "生图", "美术", "人设", "定妆", "三视图", "四宫格", "场景图", "空景", "资产图", "润色", "洗图", "重打光", "质感前置", "定调", "伪透视", "海报"),
        "title": "美学图像独立赛道（三轨隔离 · 仅生图 · 零口令自动润色）",
        "track": "独立图片线（art-image，严禁混入视频/音频规则）",
        "case_indexes": [],
        "skill_refs": [
            ".claude/skills/art-image/SKILL.md",
            ".claude/skills/art-image/references/质感前置与场景美学自动润色引擎.md",
            ".claude/skills/art-image/references/生图提示词手册.md",
            ".claude/skills/art-image/references/电影感生图流派与分模型模板.md",
            ".claude/skills/cam-shot/references/非真人与顶级CG全局视觉定调库.md",
            "原始素材/art-image/索引.md",
        ],
        "bug_ids": ["错60", "错62", "错64"],
        "extra_audit": None,
    },
    "audio": {
        "aliases": ("audio", "audio15", "seedaudio1.5", "seed-audio-1.5", "音效", "音效1.5", "配乐", "音频", "声音", "seed-audio", "提示词转音效", "视频重配音", "音频分轨", "视频翻配"),
        "title": "Doubao-Seed-Audio 1.5 独立全模态音频赛道（三轨隔离 · 仅音频）",
        "track": "独立音频 1.5 线（audio-seed15，跑 tools/check_audio15.py，严禁混入视频/图片规则与 check_errors.py）",
        "case_indexes": [],
        "skill_refs": [
            ".claude/skills/audio-seed15/SKILL.md",
            ".claude/skills/audio-seed15/references/全模态用法与API迁移规格.md",
            ".claude/skills/audio-seed15/references/时间轴技法与完整项目案例集.md",
            ".claude/skills/audio-seed15/references/HTML动画与混剪配音成片工作流.md",
            ".claude/skills/audio-seed/references/音效武器库映射与配乐编排库.md",
            ".claude/skills/cam-transitions/references/情绪音效与声音桥设计库.md",
        ],
        "bug_ids": ["错63"],
        "extra_audit": None,
    },
    "reverse": {
        "aliases": ("reverse", "反推", "视频反推", "拉片", "复刻", "1:1", "反推强化", "二次加工", "重锻", "modea", "modeb", "modec", "多机位重拍", "换机位重拍", "recov", "re-coverage"),
        "title": "全题材视频反推 × 四轨分流二次导演重锻枢纽（剧情/表演/分镜/动作）",
        "track": "视频执行线总枢纽（工位/视频反推.md → exec-seedance25 + cam-shot + perf-* + fight-combat）",
        "case_indexes": [
            "范例/动作-打斗/索引.md",
            "范例/镜头-转场/索引.md",
            "范例/真人情绪表演/索引.md",
            "范例/科幻悬疑/索引.md",
            "范例/国风修仙/索引.md",
        ],
        "skill_refs": [
            ".claude/skills/exec-seedance25/references/视频反推与二次重锻工作流.md",
            ".claude/skills/exec-seedance25/references/V2V二次多机位覆盖与平面站位工程.md",
            ".claude/skills/cam-shot/references/反推镜头DNA与AI稳定性重建.md",
            ".claude/skills/fight-combat/SKILL.md",
            ".claude/skills/fight-combat/references/3A动作导演实战操控手册.md",
            ".claude/skills/fight-combat/references/高能写法-实拍与CG.md",
            ".claude/skills/fight-combat/references/高能写法-动画与仙侠.md",
            ".claude/skills/fight-combat/references/受力破坏与特效.md",
            ".claude/skills/fight-combat/references/动作语言.md",
            ".claude/skills/fight-combat/references/角色设定与身体动力学.md",
            ".claude/skills/fight-combat/references/多人调度与近战拆招.md",
            ".claude/skills/fight-combat/references/无双割草与高燃风格化技法.md",
            ".claude/skills/cam-shot/references/空间与调度.md",
            ".claude/skills/cam-shot/references/镜头配方.md",
            ".claude/skills/cam-shot/references/实战运镜指令与裂变库.md",
            ".claude/skills/cam-transitions/references/导演实战转场进阶句式库.md",
            ".claude/skills/cam-transitions/references/情绪音效与声音桥设计库.md",
            ".claude/skills/perf-restrained/SKILL.md",
            ".claude/skills/perf-restrained/references/Tigran五阶表演调度与活眼任务卡.md",
            ".claude/skills/perf-explosive/SKILL.md",
        ],
        "bug_ids": [
            "错65", "错64", "错30", "错33", "错34", "错46", "错47",
            "错29", "错31", "错32", "错55", "错56",
        ],
        "extra_audit": ".claude/skills/fight-combat/references/打斗审核.md",
    },
    "cinema": {
        "aliases": ("cinema", "电影感", "写实电影", "冷峻", "留白", "余韵", "纪实失稳", "压迫感", "不靠哭戏", "四拍合一", "情绪卡点", "情绪节奏", "节奏感", "卡点", "反流水账", "四层控光", "单源真光", "fov", "视场角", "短剧视感", "强视感", "激进机位", "侧45度", "空间限位", "群像", "反规则", "软化预算", "反万能雾", "手持分级", "转场裂变", "默奇", "eyetrace", "防融化", "构图裂变", "运镜裂变", "视差", "短边窒息", "镜内重构", "速度曲线", "防漂移"),
        "title": "写实电影感张力 × 四拍合一情绪节奏卡点 × 短剧强视感按需分支（隔离打斗）",
        "track": "视频/剧作按需表现力增强线（cam-shot + perf-restrained + script-shanyin 电影张力，按需可配合 FOV/四层控光/物理量化锚点/短剧强视感）",
        "case_indexes": [
            "范例/真人情绪表演/索引.md",
            "范例/TVC/索引.md",
        ],
        "skill_refs": [
            ".claude/skills/cam-director/references/导演库总表.md",
            ".claude/skills/cam-director/references/导演思维.md",
            ".claude/skills/cam-shot/SKILL.md",
            ".claude/skills/cam-shot/references/情绪节奏卡点与反平淡接口.md",
            ".claude/skills/script-shanyin/references/genre-wonder-emotion-craft.md",
            ".claude/skills/perf-restrained/SKILL.md",
            ".claude/skills/perf-restrained/references/Tigran五阶表演调度与活眼任务卡.md",
            ".claude/skills/cam-shot/references/镜头配方.md",
            ".claude/skills/cam-shot/references/叙事运镜机制.md",
            ".claude/skills/cam-shot/references/摄影机状态与连贯.md",
            ".claude/skills/cam-shot/references/情境化全局影调与器材美学库.md",
            ".claude/skills/cam-shot/references/空间与调度.md",
            ".claude/skills/cam-transitions/references/转场全集.md",
            ".claude/skills/cam-transitions/references/导演实战转场进阶句式库.md",
        ],
        "bug_ids": ["错65", "错46", "错52", "错49", "错57", "错62"],
        "extra_audit": None,
    },
    "script": {
        "aliases": ("script", "编剧", "剧本", "山音", "故事", "大纲", "反转", "悬念", "台词", "喜剧", "恐怖", "电影剧本"),
        "title": "山音剧本创编 × 20 部电影原剧本解剖索引赛道（轻量路由，不扫 50 万字全文）",
        "track": "剧本层（工位/编剧.md → script-shanyin；剧本定稿前严禁抢跑切入视频提示词）",
        "case_indexes": [],
        "skill_refs": [
            ".claude/skills/script-shanyin/SKILL.md",
            ".claude/skills/script-shanyin/references/core/00-foundation.md",
            ".claude/skills/script-shanyin/references/dialogue-aesthetics.md",
            ".claude/skills/script-shanyin/references/duanju-retention-hooks.md",
            ".claude/skills/script-shanyin/references/genre-wonder-emotion-craft.md",
            ".claude/skills/script-shanyin/references/genre-horror-craft.md",
            ".claude/skills/script-shanyin/references/genre-scifi-action-craft.md",
            ".claude/skills/script-shanyin/references/script-master-index.md",
        ],
        "bug_ids": ["错01", "错02", "错05", "错06", "错07", "错08", "错14", "错24", "错25"],
        "extra_audit": None,
    },
    "clay": {
        "aliases": ("clay", "白模", "白膜", "白模预演", "白膜预演", "转白模", "转白膜", "红蓝白模", "3d白模", "blender", "blender3d", "three.js", "threejs", "白模换皮", "脱壳换皮", "二次v2v"),
        "title": "独立支线｜Blender 3D / 白模预演调用体系（单独任务包，不介入默认主线）",
        "track": "独立支线任务（工位/白模预演.md → 实拍转白模通用/特化脚本 × 二次V2V运镜 × Blender/Three.js预演 × 350–550字净版换皮）",
        "case_indexes": [],
        "skill_refs": [
            ".claude/skills/exec-seedance25/references/Blender3D与白模预演调用体系.md",
            ".claude/skills/exec-seedance25/references/影视对标锚点与双档骨架法.md",
            ".claude/skills/exec-seedance25/references/V2V二次多机位覆盖与平面站位工程.md",
            ".claude/skills/exec-seedance25/SKILL.md",
            "原始素材/art-image/索引.md",
        ],
        "bug_ids": ["错67", "错66", "错60", "错55"],
        "extra_audit": None,
    },
    "kling45": {
        "aliases": ("kling45", "kling4.5", "kling 4.5", "可灵4.5", "可灵45", "可灵打斗", "全能参考", "特摄升级"),
        "title": "独立分支｜Kling 4.5 Preview 强衔接狂暴动作与全能参考引擎（隔离 Seedance 2.5）",
        "track": "Kling 4.5 独立执行线（工位/可灵45导演.md → exec-kling45 × fight-combat 写实近战与克制特效，不跑 check_errors.py）",
        "case_indexes": [],
        "skill_refs": [
            ".claude/skills/exec-kling45/SKILL.md",
            ".claude/skills/exec-kling45/references/Kling45强衔接与全能参考实战引擎.md",
            ".claude/skills/fight-combat/references/写实近战截拳道与咏春独立插件卡.md",
            ".claude/skills/fight-combat/references/受力破坏与特效.md",
            ".claude/skills/fight-combat/references/3A动作导演实战操控手册.md",
            ".claude/skills/fight-combat/references/连招突进与攻防技法库.md",
            ".claude/skills/cam-shot/references/空间与调度.md",
            ".claude/skills/cam-shot/references/非真人与顶级CG全局视觉定调库.md",
            ".claude/skills/cam-shot/references/反推镜头DNA与AI稳定性重建.md",
        ],
        "bug_ids": [],
        "extra_audit": None,
    },
}


def resolve_preset(name):
    key = name.strip().lower()
    for pid, cfg in PRESETS.items():
        if key == pid or key in [a.lower() for a in cfg["aliases"]]:
            return pid, cfg
    return None, None


def tokenize(query):
    if not query:
        return []
    raw = re.split(r"[\s,，、/|；;+]+", query.strip())
    tokens = [t.strip() for t in raw if t.strip()]
    return list(dict.fromkeys(tokens))


def read_text(rel_or_abs):
    path = rel_or_abs if os.path.isabs(rel_or_abs) else os.path.join(ROOT, rel_or_abs)
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read()


def relpath(path):
    return os.path.relpath(path, ROOT).replace("\\", "/")


def score_text(text, tokens, title=""):
    if not tokens:
        return 1
    low = text.lower()
    tlow = title.lower()
    score = 0
    matched = 0
    for tok in tokens:
        tl = tok.lower()
        c_title = tlow.count(tl)
        c_body = low.count(tl)
        if c_title or c_body:
            matched += 1
            score += c_title * 8 + min(c_body, 6) * 2
    if matched == len(tokens) and len(tokens) > 1:
        score += 10
    return score


def parse_bug_entries():
    text = read_text(BUG_FILE)
    pat = re.compile(r"^### (错\d+)｜(.+)$", re.M)
    matches = list(pat.finditer(text))
    entries = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[m.start():end].strip()
        # 抽核心“正确做法”或“本该拦住”摘要行
        fix_m = re.search(r"-\s*\*\*正确做法[：:]\*\*(.+)", body)
        phen_m = re.search(r"-\s*\*\*现象[：:]\*\*(.+)", body)
        entries.append({
            "id": m.group(1),
            "title": m.group(2).strip(),
            "body": body,
            "fix": fix_m.group(1).strip() if fix_m else "",
            "phenomenon": phen_m.group(1).strip() if phen_m else "",
        })
    return entries


def parse_case_index_rows(index_rel):
    """解析范例分类索引.md中的案例总表与写法反查行。"""
    text = read_text(index_rel)
    cat_dir = os.path.dirname(index_rel).replace("\\", "/")
    rows = []
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or set(cells[0]) <= {"-", ":", " "} or cells[0] in ("编号", "想写", "条目"):
            continue
        # 检测是否含案例文件路径反引号
        m_file = re.search(r"`([^`]+\.md)`", line)
        resolved = None
        if m_file:
            candidate = os.path.normpath(os.path.join(ROOT, cat_dir, m_file.group(1)))
            if os.path.exists(candidate):
                resolved = relpath(candidate)
        rows.append({
            "index": index_rel,
            "code": re.sub(r"\*", "", cells[0]),
            "file": resolved,
            "line": " | ".join(cells[:4]),
            "raw": line,
        })
    return rows


def search_cases(tokens, indexes=None, top=8):
    if indexes is None:
        indexes = [relpath(p) for p in sorted(glob.glob(os.path.join(CASES_DIR, "*", "索引.md")))]
    hits = []
    seen_lines = set()
    for idx in indexes:
        if not os.path.exists(os.path.join(ROOT, idx)):
            continue
        for row in parse_case_index_rows(idx):
            key = (idx, row["line"])
            if key in seen_lines:
                continue
            seen_lines.add(key)
            sc = score_text(row["raw"], tokens, title=row["code"])
            # 案例总表行优先于反查短行（若附带文件路径）
            if row["file"] and sc > 0:
                sc += 3
            if sc > 0 or not tokens:
                hits.append((sc, row))
    hits.sort(key=lambda x: (-x[0], x[1]["index"], x[1]["code"]))
    return hits[:top]


def search_skills(tokens, candidates=None, include_scripts=False, top=8):
    if candidates is None:
        all_md = sorted(glob.glob(os.path.join(SKILLS_DIR, "**", "*.md"), recursive=True))
        candidates = []
        for p in all_md:
            rp = relpath(p)
            if not include_scripts and "/script-shanyin/references/scripts/" in rp:
                continue
            candidates.append(rp)
    hits = []
    for rp in candidates:
        full = os.path.join(ROOT, rp)
        if not os.path.exists(full):
            continue
        text = read_text(rp)
        # 找命中的小节标题
        sec_pat = re.compile(r"^#{1,3}\s+(.+)$", re.M)
        headings = [m.group(1).strip() for m in sec_pat.finditer(text)]
        title_str = rp + " " + " ".join(headings[:20])
        sc = score_text(text, tokens, title=title_str)
        if sc <= 0 and tokens:
            continue
        matched_heads = []
        if tokens:
            for h in headings:
                if any(t.lower() in h.lower() for t in tokens):
                    matched_heads.append(h)
        hits.append((sc, rp, matched_heads[:5], len(text)))
    hits.sort(key=lambda x: (-x[0], x[1]))
    return hits[:top]


def search_bugs(tokens, fixed_ids=None, top=10):
    entries = parse_bug_entries()
    by_id = {e["id"]: e for e in entries}
    hits = []
    added = set()
    if fixed_ids:
        for bid in fixed_ids:
            if bid in by_id:
                e = by_id[bid]
                sc = score_text(e["body"], tokens, title=e["title"]) + 20
                hits.append((sc, e))
                added.add(bid)
    if tokens:
        for e in entries:
            if e["id"] in added:
                continue
            sc = score_text(e["body"], tokens, title=e["id"] + " " + e["title"])
            if sc > 0:
                hits.append((sc, e))
    hits.sort(key=lambda x: (-x[0], int(x[1]["id"][1:])))
    return hits[:top]


def extract_slice(file_rel, item_spec):
    """按层级（## 向下包含全部子 ### 直到下一个 ##；### 到下一个 ##/###）定点提取切片，返回 (rel, title, body) 或 None。"""
    path = file_rel if os.path.isabs(file_rel) else os.path.join(ROOT, file_rel)
    if not os.path.exists(path):
        return None
    text = read_text(path)
    pat = re.compile(r"^(#{2,3})\s+(.+)$", re.M)
    heads = list(pat.finditer(text))

    def section_end(idx):
        lvl = len(heads[idx].group(1))
        for j in range(idx + 1, len(heads)):
            if len(heads[j].group(1)) <= lvl:
                return heads[j].start()
        return len(text)

    spec = item_spec.strip()
    target = None
    # 1. 优先匹配 错NN
    if re.fullmatch(r"错\d+", spec):
        for i, h in enumerate(heads):
            if h.group(2).strip().startswith(spec):
                target = (h.group(2).strip(), text[h.start():section_end(i)].strip())
                break
    # 2. 纯数字：先按 "第N条" / "第 N 条" 匹配，其次按小节序号匹配
    if target is None and spec.isdigit():
        num = int(spec)
        item_re = re.compile(rf"第\s*{num}\s*条(?!\d)")
        for i, h in enumerate(heads):
            if item_re.search(h.group(2)):
                target = (h.group(2).strip(), text[h.start():section_end(i)].strip())
                break
        if target is None and 1 <= num <= len(heads):
            h = heads[num - 1]
            target = (h.group(2).strip(), text[h.start():section_end(num - 1)].strip())
    # 3. 按关键词模糊匹配小节标题
    if target is None:
        sl = spec.lower()
        for i, h in enumerate(heads):
            if sl in h.group(2).lower():
                target = (h.group(2).strip(), text[h.start():section_end(i)].strip())
                break
    if target is None:
        return (relpath(path), None, None)
    return (relpath(path), target[0], target[1])


def slice_file(file_rel, item_spec=None, max_chars=2600):
    path = file_rel if os.path.isabs(file_rel) else os.path.join(ROOT, file_rel)
    if not os.path.exists(path):
        print(f"错误：找不到文件 {file_rel}", file=sys.stderr)
        return 1
    text = read_text(path)
    # 识别分条标题（兼容 ## 第N条、### 第 N 条、## 片段一、### 错NN｜、## 提示词、任意 ## 标题）
    pat = re.compile(r"^(#{2,3})\s+(.+)$", re.M)
    heads = list(pat.finditer(text))
    if not item_spec:
        def section_end(idx):
            lvl = len(heads[idx].group(1))
            for j in range(idx + 1, len(heads)):
                if len(heads[j].group(1)) <= lvl:
                    return heads[j].start()
            return len(text)

        # 列出文件内所有可切片条目目录
        print(f"=== 文件目录：{relpath(path)}（共 {len(text)} 字，{len(heads)} 个小节）===")
        for idx, h in enumerate(heads, 1):
            seg_len = section_end(idx - 1) - h.start()
            print(f"  [{idx:02d}] {h.group(1)} {h.group(2).strip()}  ({seg_len} 字)")
        return 0

    rel, title, body = extract_slice(file_rel, item_spec)
    if title is None:
        print(f"未在 {rel} 中找到匹配「{item_spec.strip()}」的条目。去掉 --item 可查看全部目录。", file=sys.stderr)
        return 1

    print(f"=== 定点切片：{rel} :: {title}（原长 {len(body)} 字）===")
    if len(body) > max_chars:
        print(body[:max_chars])
        print(f"\n... [已按 --max-chars {max_chars} 截断，剩余 {len(body) - max_chars} 字；如需全文请调大 --max-chars]")
    else:
        print(body)
    return 0


def run_preset(preset_name, query, top=8):
    pid, cfg = resolve_preset(preset_name)
    if not cfg:
        valid = ", ".join(PRESETS.keys())
        print(f"错误：未知预设「{preset_name}」，可选：{valid}（或中文题材名如 打斗/情绪/广告/动画/短剧/生图/音效）", file=sys.stderr)
        return 1
    tokens = tokenize(query)
    print(f"【v4.0 赛道自动调度包】{cfg['title']}（preset={pid}）")
    print(f"【所属物理轨道】{cfg['track']}")
    if tokens:
        print(f"【匹配关键词】{' / '.join(tokens)}")

    # 1. 推荐范例索引命中（三轨隔离：image/audio 不读视频范例）
    if cfg["case_indexes"]:
        print("\n## 1. 推荐调用标杆范例（由 case-scout 定点 --slice 抽 2-3 条骨架，只取机制不抄剧情）")
        case_hits = search_cases(tokens, indexes=cfg["case_indexes"], top=top)
        if not case_hits and tokens:
            # 关键词太偏时退回展示该赛道索引默认头部标杆
            case_hits = search_cases([], indexes=cfg["case_indexes"], top=min(top, 6))
        for sc, row in case_hits:
            file_hint = f"  --> 切片命令: python tools/search_kb.py --slice {row['file']} --item 1" if row["file"] else ""
            print(f"  - [{row['code']}] ({row['index']}) {row['line']}{file_hint}")

    # 2. 推荐深度技法卡
    print("\n## 2. 必读/高匹配深度技法卡（按需精读命中章节）")
    skill_hits = search_skills(tokens, candidates=cfg["skill_refs"], top=len(cfg["skill_refs"]))
    if not skill_hits:
        skill_hits = search_skills([], candidates=cfg["skill_refs"], top=len(cfg["skill_refs"]))
    for sc, rp, heads, nchars in skill_hits[:top]:
        h_str = f" | 命中节：{'；'.join(heads[:3])}" if heads else ""
        print(f"  - `{rp}`（{nchars} 字，匹配度 {sc}）{h_str}")

    # 3. 必查 Bug 库红线
    print("\n## 3. 写前必查 Bug 库红线（由 bug-auditor 汇总 Top 5 黑名单先钉死再落笔）")
    bug_hits = search_bugs(tokens, fixed_ids=cfg["bug_ids"], top=max(top, 10))
    for sc, e in bug_hits:
        fix_short = (e["fix"][:85] + "…") if len(e["fix"]) > 85 else e["fix"]
        print(f"  - **{e['id']}｜{e['title']}**")
        if fix_short:
            print(f"    正确做法：{fix_short}")
    if cfg["extra_audit"]:
        print(f"  - ★ 赛道专属审核表：`{cfg['extra_audit']}`")
    if pid in ("fight", "reverse"):
        print("\n## 4. ★ 轻量 1+1+1 导演选型与动作空间锚点（错66 · 防四不像）")
        print("  - 写前先列 3 行《战斗空间距离演化表》：① 开场 Z 轴纵深/高低位远距＋冲突先手（禁横版两步站桩）；② 双人变身走单主体交替硬切（禁同框贴脸）；③ 动作与距离强匹配（远距才冲刺）。")
        print("  - 防四不像减法纪律：仅锁 1 套影调底座（如 CG-07 或写实 D）＋ 1 档特效强度 ＋ 1 种节奏体系，严禁堆砌多套冲突规则。")
    elif pid in ("drama", "emotion", "tvc", "cinema"):
        print("\n## 4. ★ 轻量 1+1+1 导演选型锚点（防模糊需求退回平庸 × 防四不像）")
        print("  - 若用户需求宽泛，由 flash `case-scout` 在隔离上下文做减法：仅选「1 套唯一影调预设（A–H）＋ 1 招最贴题的大师手法/反规则（查导演库总表后单点切 1 条）＋ 1 种节奏定位（四拍合一/短剧强视感 OR 冷峻留白，二选一不打架）」。")
        print("  - 核对物理空间限位与 3+ 人群像 A/B 双层；唯美人像 TVC 必带逐镜独立【光线重点】（错62）；严禁贪多拼出四不像。")
    elif pid == "anime":
        print("\n## 4. ★ 轻量动画导演锚点（物理隔离真人线 × 防四不像）")
        print("  - 写前锁死唯一美学光谱（A–E 择一，绝不混拼），过净版排版锁（正文零 `@`、整数秒括号），文戏按需挂四拍合一换轨。")
    elif pid == "image":
        print("\n## 4. ★ 独立生图锚点（三轨隔离 × 外科剥离合同）")
        print("  - 风格写首句＋分模型隔离否定词（Nano Banana/GPT-4o 全正向禁写不要）；交付给视频线必附《@图片N 外科剥离合同》禁灰底/立正/分格线。")
    elif pid == "audio":
        print("\n## 4. ★ 独立音频 1.5 锚点（三轨隔离 × check_audio15.py）")
        print("  - 先判 T2A/TA2A/TV2A/分轨/翻配四模式之一，>30s 必用五段式时间轴＋锚定中文语速 2.2–3.5 字/秒，严禁混入视频语法。")
    elif pid == "script":
        print("\n## 4. ★ 山音编剧锚点（严守编剧→导演硬闸门）")
        print("  - 仅按需单点 `--slice` 对应电影原剧本解剖或类型工艺卡，绝不整库吞读；剧本未定稿前严禁抢跑输出视频提示词。")
    return 0


def selftest():
    """供 tools/check_kb.py 调用的轻量自检，确保检索器全链路可用。"""
    ok = True
    # 1. 验证所有预设里的路径都真实存在
    for pid, cfg in PRESETS.items():
        for rel in cfg["case_indexes"] + cfg["skill_refs"] + ([cfg["extra_audit"]] if cfg["extra_audit"] else []):
            if not os.path.exists(os.path.join(ROOT, rel)):
                print(f"search_kb 自检失败：预设 {pid} 引用了不存在的文件 {rel}")
                ok = False
    # 2. 验证错误库能解析 >= 66 条且命中 错64 / 错65 / 错66
    bugs = parse_bug_entries()
    if len(bugs) < 66 or not any(b["id"] == "错66" for b in bugs):
        print(f"search_kb 自检失败：错误库解析异常（仅解析到 {len(bugs)} 条）")
        ok = False
    # 3. 验证打斗检索能命中 A10/A07 和 错33/错64
    c_hits = search_cases(["一镜到底", "动量"], indexes=["范例/动作-打斗/索引.md"], top=5)
    if not any("A10" in r["code"] for _, r in c_hits):
        print("search_kb 自检失败：未能从动作-打斗索引检索命中 A10")
        ok = False
    b_hits = search_bugs(["对拼", "倒塌"], fixed_ids=["错33", "错64"], top=5)
    if not any(e["id"] == "错64" for _, e in b_hits):
        print("search_kb 自检失败：未能从错误库检索命中 错64")
        ok = False
    # 4. 验证技能检索能命中 3A动作导演实战操控手册 与 视频反推与二次重锻工作流
    s_hits = search_skills(["动量", "实体化"], top=5)
    if not any("3A动作导演实战操控手册.md" in rp for _, rp, _, _ in s_hits):
        print("search_kb 自检失败：未能从技能库命中 3A动作导演实战操控手册.md")
        ok = False
    r_hits = search_skills(["反推", "站桩", "洗毒"], top=5)
    if not any("视频反推与二次重锻工作流.md" in rp for _, rp, _, _ in r_hits):
        print("search_kb 自检失败：未能从技能库命中 视频反推与二次重锻工作流.md")
        ok = False
    # 5. 验证 ## 层级切片向下包含子 ### 正文（修复 500 式空切 Bug）
    sl_res = extract_slice(".claude/skills/fight-combat/references/国漫七系特效视觉内核库.md", "纳米系")
    if not sl_res or not sl_res[2] or len(sl_res[2]) < 500:
        got_len = len(sl_res[2]) if sl_res and sl_res[2] else 0
        print(f"search_kb 自检失败：500式「纳米系」层级切片异常（仅 {got_len} 字）")
        ok = False
    # 6. 验证 v4.8 新机制检索链路命中（短剧强视感按需分支 + 八类空间技能轨迹）
    v48_cam = search_skills(["短剧强视感", "空间限位"], candidates=PRESETS["cinema"]["skill_refs"], top=5)
    if not any("情绪节奏卡点与反平淡接口.md" in rp for _, rp, _, _ in v48_cam):
        print("search_kb 自检失败：cinema 预设未能命中 v4.8「短剧强视感」")
        ok = False
    v48_fgt = search_skills(["空间技能轨迹", "追逐割草"], candidates=PRESETS["fight"]["skill_refs"], top=5)
    if not any("受力破坏与特效.md" in rp for _, rp, _, _ in v48_fgt):
        print("search_kb 自检失败：fight 预设未能命中 v4.8「空间技能轨迹」")
        ok = False
    return ok


def main():
    ap = argparse.ArgumentParser(description="short-drama-kb v4.5 统一轻量检索与定点切片工具")
    ap.add_argument("query", nargs="*", help="检索关键词（空格分隔）")
    ap.add_argument("--mode", choices=("all", "cases", "skills", "bugs", "visual"), default="all", help="检索范围")
    ap.add_argument("--preset", help="赛道预设：fight/打斗、reverse/反推、emotion/情绪、tvc/广告、anime/动画、drama/短剧、image/生图、audio/音效、audio15/音效1.5")
    ap.add_argument("--slice", dest="slice_path", help="定点切片的目标文件相对路径")
    ap.add_argument("--item", help="与 --slice 配合：条号(如 1)、错误号(如 错64)或小节关键词；省略则列出目录")
    ap.add_argument("--max-chars", type=int, default=2600, help="切片输出最大字符数（默认 2600）")
    ap.add_argument("--top", type=int, default=8, help="每模块返回条数上限（默认 8）")
    ap.add_argument("--include-scripts", action="store_true", help="技能检索时额外包含 20 部全本电影剧本解剖库")
    ap.add_argument("--selftest", action="store_true", help="运行自检")
    args = ap.parse_args()

    if args.selftest:
        ok = selftest()
        print("search_kb 自检通过" if ok else "search_kb 自检失败")
        sys.exit(0 if ok else 1)

    if args.slice_path:
        sys.exit(slice_file(args.slice_path, args.item, args.max_chars))

    query_str = " ".join(args.query).strip()
    if args.preset:
        sys.exit(run_preset(args.preset, query_str, top=args.top))

    tokens = tokenize(query_str)
    if not tokens:
        ap.print_help()
        sys.exit(0)

    if args.mode in ("all", "cases"):
        print("=== 范例库命中（范例/*/索引.md）===")
        for sc, row in search_cases(tokens, top=args.top):
            fh = f"  --> `--slice {row['file']}`" if row["file"] else ""
            print(f"  [{sc:02d}] ({row['index']}) {row['line']}{fh}")
        print()

    if args.mode in ("all", "skills"):
        print("=== 技能技法库命中（.claude/skills/）===")
        for sc, rp, heads, nchars in search_skills(tokens, include_scripts=args.include_scripts, top=args.top):
            hs = f" | 节：{'；'.join(heads[:3])}" if heads else ""
            print(f"  [{sc:02d}] `{rp}` ({nchars}字){hs}")
        print()

    if args.mode in ("all", "bugs"):
        print("=== 错误库命中（工位/_共用/错误库.md）===")
        for sc, e in search_bugs(tokens, top=args.top):
            print(f"  [{sc:02d}] {e['id']}｜{e['title']}")
            if e["fix"]:
                print(f"       正确做法：{e['fix'][:110]}")
        print()

    if args.mode in ("all", "visual") and os.path.exists(VISUAL_INDEX):
        vtext = read_text(VISUAL_INDEX)
        vhits = [ln.strip() for ln in vtext.splitlines() if ln.strip().startswith("|") and any(t.lower() in ln.lower() for t in tokens)]
        if vhits:
            print("=== 视觉学习专题命中（原始素材/art-image/索引.md）===")
            for ln in vhits[:args.top]:
                print(f"  {ln}")
            print()


if __name__ == "__main__":
    main()
