# sundry ignore

![Sundry ignore 命令展示图。该命令用于管理 winget-tools 中的检测脚本的忽略字段。](/command/ignore.png)

- 别名：`忽略`, `检查忽略`, `ignore`
- 作用：**管理 [winget-tools](https://github.com/DuckDuckStudio/winget-tools/) 中的检测脚本的忽略字段。**
- 用法：`sundry ignore <add/remove/edit/list> [忽略字段] [理由]`
- 示例:
  - 添加忽略字段：`sundry ignore add "https://www.argyllcms.com/" "服务器冲不动咖啡 (418)"`
  - 移除忽略字段：`sundry ignore remove "https://www.argyllcms.com/" "又冲得动了"`
  - 编辑忽略字段：`sundry ignore edit`
  - 列出所有忽略字段：`sundry ignore list`

> [!WARNING]
> 该命令计划在未来的 Sundry 中移除。
