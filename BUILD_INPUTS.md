# 当前汉化构建输入

构建入口为 `tools/build_confirmed.py`。文本、字幕、术语和图片标签存放于 `translation/`；字库使用 `fonts/NotoSansSC-wght500.ttf`（思源黑体 500）。

图片使用 `assets/confirmed_textures/manifest.json` 和 `images/` 中以稳定 ID 命名的 PNG。清单保存游戏纹理位置、裁切框、原文和译文；`source_catalog.json` 用于原始标题与图鉴标签映射，`revision_catalog.json` 用于识别尚未更新的旧图。构建时将结构化素材打包到临时目录以供现有编码器使用，默认构建不读取用户提供的 ZIP。原 ZIP 的摘要仅作为清单中的历史来源记录。修改 PNG 后无需手动刷新摘要；应同时确认清单中的文字和纹理信息仍准确。后续 ZIP 可通过 `python3 tools/import_confirmed_textures.py 图片包.zip 分图索引.json` 转为结构化输入；索引须包含已登记的稳定 ID 和对应文件名。导入后检查译文、素材与游戏内效果，再提交结构化文件。

当前 236 张图片由原 191 张、r23 修订、额外 45 张和 r24 标题修订合并得到；“杨格斯一行人的家”使用 r23。转换后的临时包与迁移前合并包逐字节一致（SHA-256 `c994a87ba2460b2c2ede02d98898ff30c46b4edc26a0324812d882b779693833`）。

原版游戏 ISO、BIOS、用户提供的 ZIP 和 `build/` 下的生成物不纳入仓库。构建需要用户自行提供原版 ISO（本项目使用的源 ISO SHA-256 为 `e2d02ccd0ea70c8ed91cd6ea05f142139e51b7f70db06cd15d0fbd4f8fa9464d`），以及兼容的本机 LHA 编码器和跟踪器。当前环境路径为 `build/lha-repro/lha-8192` 和 `build/lha-repro/lha-tracer`，可通过 `--lha`、`--tracer` 指定。

```bash
python3 -m unittest discover -s tests -q
python3 tools/build_confirmed.py 'local/Dragon Quest - Shounen Yangus to Fushigi no Dungeon (Japan, Asia).iso' build/confirmed-next
```

构建校验和字幕区域回读不等于模拟器画面、自动换行、声音或完整流程验证。每完成一批修正并通过相应验证后提交相关源文件和审查记录；ISO 保留在本地 `build/`。

迁移验证：ZIP 流程的 r169 与结构化输入流程的 r170 最终 ISO 已用 `cmp` 逐字节比较，一致；两者 SHA-256 均为 `107d1f65668bc385ddc87e0255c3b97414544794c01eec432d0055cfff1550c7`。r170 的已登记字幕区域及其余 MOV 字节已回读验证。
