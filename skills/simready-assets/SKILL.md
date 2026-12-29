---
name: simready-assets
description: 在 Blender 项目中搜索 NVIDIA SimReady USD 道具、估算单件依赖包大小、按需下载到已核验的 macOS SMB 资产共享并复核贴图和来源。
---

从技能目录运行 python3 scripts/simready.py search KEYWORD。使用英文关键词。用 plan ASSET_ID 核对固定版本的文件数与字节数。检索与估算仅访问元数据。没有明确的素材需求时到此停止。

下载前核对管理界面内的 NAS、卷、共享、用户权限、卷可用量、共享配额和剩余量，再确认实际 SMB 挂载。无限额时使用当前用户有效可用量。保留备份、日志及轮换空间，脚本最低要求两倍包大小加 1 GiB。任何信息不明或空间不足时暂停写入。禁止临时挂载、链接替代、创建卷根目录或改用本地缓存。

按需调用 python3 scripts/simready.py fetch ASSET_ID --root "$LIBRARY" --server "$SERVER" --share "$SHARE" --volume "$VOLUME" --volume-free "$VOLUME_FREE" --share-free "$SHARE_FREE"。容量用字节，卷名和容量需人工核实，脚本只自动核实 SMB 身份及客户端可用量。使用已有共享下的实际目录，敏感配置留在本机。下载失败先查错误，勿覆盖残缺或冲突包。

用副本导入 Blender，保留相对引用。核尺寸、朝向、法线、贴图、透明与粗糙度；核实 USD 变体和材质可用性。源文件校验通过不代表着色或物理行为一致。保留包内许可、receipt.json、来源链接、署名及修改说明。
