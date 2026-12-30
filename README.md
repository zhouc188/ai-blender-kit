# AI Blender Kit

用中文向 Codex 等 AI 助手说明要做的模型、镜头或道具。仓库提供五个可单独使用的技能、三个 Python 脚本，以及可复制的制作记录和提示词。

| 任务 | 技能 | 可验证的结果 |
|---|---|---|
| 建模与工程检查 | [blender-production](skills/blender-production/SKILL.md) | 工程网格、尺寸、摄像机和贴图的 JSON 报告 |
| 产品、角色与实景镜头 | [blender-shot-design](skills/blender-shot-design/SKILL.md) | 分镜、对照预览与抽查帧记录 |
| 赛璐璐角色材质 | [blender-cel-shading](skills/blender-cel-shading/SKILL.md) | 明暗阈值、刘海投影及动画阴影对照验收 |
| NVIDIA SimReady 道具 | [simready-assets](skills/simready-assets/SKILL.md) | 按名称查找、估算单件容量、校验入库 |
| Quixel 扫描素材 | [quixel-assets](skills/quixel-assets/SKILL.md) | Fab 选型、单件原包容量、去重与 SHA-256 验证 |

## 快速使用

直接让助手读取 [llms.txt](llms.txt) 和 [工作约定](AGENTS.md)，再选对应技能。也可以在目标项目根目录执行以下命令，将技能装到项目内。遇到同名目录会跳过。重新打开助手会话后使用。

```sh
git clone https://github.com/zhouc188/ai-blender-kit.git
mkdir -p .agents/skills
for src in ai-blender-kit/skills/*; do
  dest=".agents/skills/$(basename "$src")"
  if [ ! -e "$dest" ] && [ ! -L "$dest" ]; then cp -R "$src" "$dest"; fi
done
```

试着说「用 blender-production 检查已保存的工程，告诉我哪些贴图缺失，并说明基础面数与导出面数的区别。」检查脚本需在 Blender 中运行，已用 5.2.2 测试。无需实时连接即可检查已保存文件。

## 只查目录，不下载模型

以下命令在仓库根目录运行，需要 Python 3.10+、curl 7.71+ 和网络。

```sh
python3 skills/simready-assets/scripts/simready.py search paint_supplies
python3 skills/simready-assets/scripts/simready.py plan paint_supplies_brush_a01
```

工具固定到 [NVIDIA 数据集版本](https://huggingface.co/datasets/nvidia/simready-assets/tree/c87614185fef57102b9c9dc1d44b5fa7a2a5d844)。示例计划为 64 个文件、132,824,006 字节。仅 fetch 写入，限已核验的 macOS SMB 共享，按版本和精确 ID 保存至 NVIDIA-SimReady 目录。请先阅读[容量和权限要求](skills/simready-assets/SKILL.md)。包内文件按 Git 对象或 LFS 摘要核验，重复请求复查已有文件，冲突时停止。下载需要在线读取清单。脚本不安装插件、不批量拉库，也不保证 USD 中所有材质均能直接还原。

## Quixel 按需选型

在仓库根目录运行以下命令。搜索返回 Fab 搜索页链接。取得单件授权下载后，用实际文件或独立包目录替换示例路径。

```sh
python3 skills/quixel-assets/scripts/quixel.py search "brushed steel"
python3 skills/quixel-assets/scripts/quixel.py plan /path/to/package.zip
```

登录、领取与格式选择通过 Fab 完成。按[入库说明](skills/quixel-assets/SKILL.md)核对来源、授权和共享容量后再运行 ingest。代码不保存登录状态，也不自动领取或整库下载。

## 制作指南

[用途与白模](docs/01-brief.md) · [涂层与反射](docs/02-materials.md) · [角色复用](docs/03-character.md) · [实景与城市](docs/04-reconstruction.md) · [运镜与物理](docs/05-motion.md) · [资产入库](docs/06-assets.md) · [回导验收](docs/07-qa.md)

从[制作记录模板](templates/SCENE.template.md)开始，选择[产品样片](prompts/product.md)、[角色换景](prompts/character.md)、[实景匹配](prompts/location.md)、[查找道具](prompts/asset.md)或[导出检查](prompts/export.md)。

[来源与工具选型](SOURCES.md)收录 8 条原帖、10 个 GitHub 项目和 2 个素材来源。[机器可读目录](registry/catalog.json)可按作者与任务查找。两个同名 blender-skills 项目分别保留。第三方工具按需选用，未打包进本仓库。

## 验证与许可

运行 `python3 -m unittest discover -s tests` 执行离线测试。下载、容量和冲突测试使用临时样本；真实环境应另验共享读写与 Blender 回导。

原创内容采用 [MIT](LICENSE)。第三方素材按[各自许可](SOURCES.md)使用。
