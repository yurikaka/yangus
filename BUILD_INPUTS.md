# 当前汉化构建输入

构建入口为 `tools/build_confirmed.py`。文本、字幕、术语和图片标签存放于 `translation/`；字库使用 `fonts/NotoSansSC-wght500.ttf`（思源黑体 500）。

图片的标准构建输入为 `assets/confirmed_textures/manifest.json` 与 `indices/` 中的逐像素调色板索引数据。每个像素使用一个字节保存索引值，4 位纹理仅允许 0–15；清单记录目标纹理、区域、索引摘要、原纹理及原版调色板摘要。构建前验证这些信息，并直接写入索引，不读取 PNG、不进行颜色量化，也不读取或生成 ZIP。`source_catalog.json` 和 `revision_catalog.json` 用于术语及旧图检查。

硬性要求：不得修改游戏原版调色板；所有汉化图片必须在导入构建前适配各自目标纹理的原版调色板。`images/` 中的 PNG 是无损编辑原稿，不是最终构建时的颜色来源。外部 ZIP 先用 `python3 tools/import_confirmed_textures.py 图片包.zip 分图索引.json` 导入编辑原稿；然后运行 `python3 tools/adapt_confirmed_textures.py 原版IMAGE.BIN`，将 PNG 转为索引数据。IMAGE.BIN 必须从原版日文 ISO 提取，转换工具验证其摘要。导入会使对应索引失效，必须重新适配才能构建。转换工具会将逐图颜色对比和误差汇总写入 `build/texture-adaptation-report/`；应审查后再提交相关结构化文件。

原版调色板无法精确表达的 PNG 颜色会在适配时发生改变。r170 的颜色报告显示 236 张中 191 张有可见颜色或透明度差异（以报告阈值为准）；199 个目标纹理的原调色板和编辑框外像素均保持一致。PNG 到游戏索引并非无损往返。

原版游戏 ISO、BIOS、用户提供的 ZIP 和 `build/` 下的生成物不纳入仓库。构建需要用户自行提供原版 ISO（本项目使用的源 ISO SHA-256 为 `e2d02ccd0ea70c8ed91cd6ea05f142139e51b7f70db06cd15d0fbd4f8fa9464d`），以及兼容的本机 LHA 编码器和跟踪器。当前环境路径为 `build/lha-repro/lha-8192` 和 `build/lha-repro/lha-tracer`，可通过 `--lha`、`--tracer` 指定。

```bash
python3 -m unittest discover -s tests -q
python3 tools/build_confirmed.py 'local/Dragon Quest - Shounen Yangus to Fushigi no Dungeon (Japan, Asia).iso' build/confirmed-next
```

构建校验和字幕区域回读不等于模拟器画面、自动换行、声音或完整流程验证。每完成一批修正并通过相应验证后提交相关源文件和审查记录；ISO 保留在本地 `build/`。

迁移验证：ZIP 流程的 r169 与结构化输入流程的 r170 最终 ISO 已用 `cmp` 逐字节比较，一致；两者 SHA-256 均为 `107d1f65668bc385ddc87e0255c3b97414544794c01eec432d0055cfff1550c7`。r170 的已登记字幕区域及其余 MOV 字节已回读验证。

r171 改为直接读取结构化 PNG，最终 ISO 与 r170 逐字节一致。r172 使用预先适配的索引数据构建，其 ISO 与 r171 逐字节一致，资源及已登记字幕区域回读通过。
