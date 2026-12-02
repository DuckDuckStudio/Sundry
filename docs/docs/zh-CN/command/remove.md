# sundry remove

![Sundry remove 命令展示图。该命令用于从上游仓库（microsoft/winget-pkgs）中移除一个指定的包的指定版本，并带上理由（如果有）后自动创建拉取请求。](/command/remove.png)

> 截图来自拉取请求：https://github.com/microsoft/winget-pkgs/pull/265074

- 别名：`移除`, `remove`
- 作用：**移除一个指定的包的指定版本**，并在移除前自动检查该版本是否确实存在问题。可以指定理由或跳过自动检查。**默认理由为“安装程序URL在GitHub Action上返回了404”。**
- 用法：`sundry remove <包标识符> <包版本> [是否跳过自动检查] [理由]`
- 示例:
  - 基本：`sundry remove DuckStudio.FufuTools 1.3.10`
  - 跳过自动检查：`sundry remove DuckStudio.FufuTools 1.3.10 True`
  - 指定理由：`sundry remove DuckStudio.FufuTools 1.3.10 "该版本存在一个已知问题"`
  - 指定理由的同时跳过自动检查：`sundry remove DuckStudio.FufuTools 1.3.10 True "该版本存在一个已知问题"`
