# 当前网页源码备份（尚待离线化完善）

`3D_Viewer.html` 是当前本地查看页的源码副本，避免它只存在于被Git忽略的exports目录。

使用时复制到生成的 `exports/v3/`，与 `station.glb` 同目录，通过本地HTTP服务访问。模型和CDN脚本必须成功加载；仅HTTP 200不表示模型已显示。

当前仍依赖Google CDN。完整离线化、启动器与浏览器测试按根目录 `AI_START_HERE.md` 执行。不要重新运行 `tools/create_boosters.py` 覆盖手工修补的网页。
