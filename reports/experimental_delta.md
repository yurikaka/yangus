# 开场研究镜像的 xdelta 往返

使用 [xdelta 上游源码](https://github.com/jmacd/xdelta)构建的 xdelta 3.2.2（Apache License 2.0），源码归档 SHA-256 `ddd456a86057dfbf5299f0b87a94e063c95543b567434b4531f0070505768f8c`。该归档取自 main，哈希记录的是本次输入，不保证上游同名地址将来保持不变。本次以 CMake 关闭 armor 和 LZMA 的本地配置编译；上游 CTest 的 7 项测试均通过。工具未纳入项目或发布。

针对原版 ISO SHA-256 `e2d02ccd0ea70c8ed91cd6ea05f142139e51b7f70db06cd15d0fbd4f8fa9464d` 和 75 条实验 ISO SHA-256 `24188595e1b74a19f8ff2207d5e1f649bf573c6ad4f20d0b17ba14cd5202158d`，生成 VCDIFF 文件 `build/opening-draft-75-delta/research.xdelta`，50,331 字节，SHA-256 `8f3556ed7df0f37f18fdbdfa7a0e48e42b3d7c564402e233064202e81b3a6bbc`。编码省略应用程序文件名头，保留 VCDIFF 窗口 Adler32；完整验证记录为本地 `build/opening-draft-75-delta/verification.json`。从原版独立解码所得 ISO 与目标 SHA-256 相同并逐字节 `cmp` 一致。

**不要依赖窗口校验判断是否为指定原版。** 本次实验将已修改的目标 ISO 错当来源，xdelta 解码仍成功并得到目标；这仅表明该差分实际引用的来源窗口在该次误用中足以重建，不代表任意错误来源都能成功。`tools/apply_xdelta.py` 因此前置核验完整源 ISO 和补丁 SHA-256，解码至同目录临时文件，再核验完整目标 SHA-256，最后以不覆盖已有文件的方式生成输出。已实测指定原版成功，误用目标作为来源被 SHA-256 门禁拒绝且未生成输出。

```sh
python3 tools/apply_xdelta.py /path/to/original.iso /path/to/research.xdelta /path/to/new.iso \
  --xdelta /path/to/xdelta3 \
  --source-sha256 e2d02ccd0ea70c8ed91cd6ea05f142139e51b7f70db06cd15d0fbd4f8fa9464d \
  --patch-sha256 8f3556ed7df0f37f18fdbdfa7a0e48e42b3d7c564402e233064202e81b3a6bbc \
  --target-sha256 24188595e1b74a19f8ff2207d5e1f649bf573c6ad4f20d0b17ba14cd5202158d
```

`tools/create_xdelta.py` 可对调用者明确指定哈希的等长镜像生成新的本地补丁，并独立解码、计算哈希及逐字节比较。两工具均不会覆盖原版；生成流程会占用额外完整 ISO 空间。

该补丁仅含少量开场初稿，尚未完成字库、剧情、后续流程和实机验证。差分虽然远小于重定位后的 ELF，不等于已证明差分字面数据不含未经授权的游戏资源；当前只保存在忽略的本地 `build/`，未公开或视为可分发成品。
