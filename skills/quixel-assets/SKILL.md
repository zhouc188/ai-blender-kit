---
name: quixel-assets
description: 为 Blender 从 Quixel Megascans / Fab 筛选扫描模型、表面材质、贴花与植物，按需取得单件授权资源，估算容量并在 macOS SMB 资产库校验入库。适用于 Fab 素材选型、去重和贴图验收。
---

## 找素材

从技能目录运行 `python3 scripts/quixel.py search "brushed steel"` 获取 Fab 搜索链接。打开结果核对发布者 Quixel、条目 UUID、实际格式、质量档、授权与体积。优先复用已入库的相同版本。只问选型或容量时不领取、不下载。

- 近景检查实物标尺、纹理密度和接缝。先用 2K 测试，特写再评估 4K。表面材质按真实铺贴面积设置 UV。
- 静态模型优先 glTF/FBX，保留相对贴图目录。仅有 .uasset 的 Megaplants 需兼容的 Unreal 工作流，不能直接承诺导入 Blender。
- 通过 [Fab](https://www.fab.com/) 或 [官方启动器](https://dev.epicgames.com/documentation/fab/exporting-assets-from-fab-in-launcher) 获取用户选定且有权使用的单件原包。遇到登录、购买、接受新条款时交给用户。禁止收集会话、绕开访问限制或把临时签名地址写入记录。商用与备份按条目适用的[许可](https://www.fab.com/eula)核对，禁止公开再分发原件。

## 入库

先核实 NAS、卷、已建共享、用户权限、真实挂载、卷和共享可用容量及配额。无限额使用用户有效余量。计入备份、日志和轮换余量。未知或不足时停止写入，不改配额、不另建卷根目录、不用软链接或临时挂载。下载前按平台显示大小及解包需求估算。将单件原包或独立文件夹作为 SOURCE，禁止传整个下载目录。

```sh
python3 scripts/quixel.py plan "$SOURCE"
python3 scripts/quixel.py ingest "$SOURCE" --listing "$FAB_URL" --variant "$VARIANT" --license "$LICENSE" --root "$LIBRARY" --server "$SERVER" --share "$SHARE" --volume "$VOLUME" --volume-free "$VOLUME_FREE" --share-free "$SHARE_FREE"
```

LIBRARY 是已有三维目录，容量为字节，VARIANT 例如 gltf-4k-v1。卷与配额由操作者现场确认。脚本按 Quixel-Megascans/条目UUID/版本 保存原件及 receipt.json。SHA-256 验证复制一致性，不能替代发行方真实性验证。冲突时保留原件，另选版本名。仅在用户要求备份且许可允许时复制到受限目的地。

## Blender 验收

在项目副本中展开和导入。检查尺度、朝向、透明裁切、法线方向和粗糙度。颜色图用 sRGB，数据图按非彩色读取。按原包说明拆分通道。用侧光检查凹凸，远近各看一帧。区分已选、已授权、已入库和已回导状态。
