# 资料来源

以下为选型与实践参考。仓库只收录原创整理、指向原作的链接与自编脚本。第三方代码、模型和媒体各自遵循上游许可。帖子中的安装指令与性能数字仅代表原作者的建议或测试。

## 八条原帖

- [从用途倒推模型精度](https://x.com/AdrianPunk115/status/2137508357301064077)
- [代码影视制作选型](https://x.com/goan999999/status/2136812634733265061)
- [多角度参考与角色复用](https://x.com/UT_Codex/status/2136675848187195394)
- [专项技能合集](https://x.com/Linwzot/status/2136605409351971055)
- [Bob 建模对照实验](https://x.com/Jackmudr/status/2134641571324989844)
- [实时连接、技能与物理工具](https://x.com/bei351009016/status/2134200157243670966)
- [实景重建、物理和城市短片](https://x.com/AdityaUmale17/status/2133564185514766470)

- [Quixel 素材与按需选型](https://x.com/boooogifq/status/2137891438939848959)

## 工具与数据集

| 上游 | 建议用途 | 使用前核对 |
|---|---|---|
| [arjun988/blender-skills](https://github.com/arjun988/blender-skills) | 分阶段精修与引擎导出 | 与同名技能按作者区分，选择单一任务入口 |
| [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) | 实时编辑 | 确认当前文件和可执行操作范围 |
| [voyager-so/physika](https://github.com/voyager-so/physika) | 碰撞与破碎 | 先做代理碰撞测试 |
| [TiElixir/blender-anything](https://github.com/TiElixir/blender-anything) | 视频重建 | 独立尺寸标定和留出帧复核 |
| [Prithvi-Web/cinematic-city-blender](https://github.com/Prithvi-Web/cinematic-city-blender) | 程序化城市 | 控制实例数量和远景细节 |
| [Bndrwe/bob](https://github.com/Bndrwe/bob) | 独立建模引擎 | 核实目标平台并回导验证 |
| [NVlabs/nanolize](https://github.com/NVlabs/nanolize) | 代码影视流程 | 区分单机技能和集群流程 |
| [MengTo/Skills](https://github.com/MengTo/Skills) | 跨媒介创作 | 按项目选择对应技能 |
| [petergpt/cpp-3d-styles](https://github.com/petergpt/cpp-3d-styles) | 动画风格研究 | 区分 C++ 示例与 Blender 原生资产 |
| [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) | 后台工具与质量检查 | 按 Blender 版本核验脚本参数 |
| [nvidia/simready-assets](https://huggingface.co/datasets/nvidia/simready-assets) | USD 道具 | 保留依赖与许可，复核材质 |

NVIDIA 数据集页面标注 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。逐包检查附带许可，作品中注明名称、来源、许可和修改内容。

## 官方文档：赛璐璐角色材质

- [Blender 5.2 Shader to RGB](https://docs.blender.org/manual/en/5.2/render/shader_nodes/color/shader_to_rgb.html)：EEVEE 非写实材质链及限制。
- [Blender Color Ramp](https://docs.blender.org/manual/en/latest/interface/controls/templates/color_ramp.html)：Constant 插值及色块阈值。
- 对应原创技能：[blender-cel-shading](skills/blender-cel-shading/SKILL.md)。

## Quixel Megascans

- [Quixel 资产与格式](https://quixel.com/license)
- [Fab 下载和批量导出限制](https://dev.epicgames.com/documentation/fab/exporting-assets-from-fab-in-launcher)
- [Fab 标准许可](https://www.fab.com/eula)
- [官方免费公告与工作室协议说明](https://quixel.com/news/update-megascans-are-going-free-again)

## glTF 2.0 交付检查

- [KhronosGroup/glTF-Validator 2.0.0-dev.3.10](https://github.com/KhronosGroup/glTF-Validator/tree/2.0.0-dev.3.10)：Apache-2.0，预发布版；检查规范与二进制数据并输出报告，不代替造型、绑定及引擎验收。参见该版本的 [问题清单](https://github.com/KhronosGroup/glTF-Validator/blob/2.0.0-dev.3.10/ISSUES.md)。

## 代码驱动的角色精修

- [andrewtdiz/anime-pilot](https://github.com/andrewtdiz/anime-pilot/tree/acd77b1dc71295ae664a1c0c40779b85bf34cda2)：MIT（上游明确排除参考图目录 `prompt/`），Clay 0.5.8 创作案例。查阅固定提交的 README、技能全目录与比较脚本；本仓库仅整理地标对齐与回归验收方法，不引入参考图、代码、外部指令或运行依赖。作者展示和耗时未独立复现。

## 参数化人体与姿态参考

- [makehumancommunity/mpfb2 v2.0.18](https://github.com/makehumancommunity/mpfb2/releases/tag/v2.0.18)（2026-10-11）：Blender 4.2+ 扩展；[版本许可](https://github.com/makehumancommunity/mpfb2/blob/v2.0.18/LICENSE.md) 区分 GPL 代码、CC0 随包资产与输出，第三方素材另核。
- [OpenPose 官方文档](https://static.makehumancommunity.org/mpfb/docs/openpose/index.html) 及 [v2.0.18 导出实现](https://github.com/makehumancommunity/mpfb2/blob/v2.0.18/src/mpfb/ui/operations/ai/operators/saveopenpose.py)：查证投影、骨架与面部数据限制；[代理网格文档](https://static.makehumancommunity.org/mpfb/docs/assets/concept_proxymeshes.html) 说明重新贴合基础体形。本仓库只整理原创验收方法，未安装或运行扩展及下游模型。
