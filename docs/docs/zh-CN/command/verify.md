# sundry verify

![Sundry verify 命令展示图。该命令用于测试本地或 PR 上的清单的安装和卸载，并获取注册表变更。](/command/verify.png)

- 别名：`verify`, `验证`
- 作用：**用于测试本地或 PR 上的清单的安装和卸载，并获取 ARP 条目变更。**
- 用法:
  - 本地仓库清单：`sundry verify <包标识符> <包版本>`
  - 指定清单文件夹：`sundry verify <清单文件夹路径>`
  - PR 清单：`sundry verify <PR链接>`
- 示例:
  - 测试本地仓库清单：`sundry verify DuckStudio.FufuTools 1.3.10`
  - 测试指定清单文件夹：`sundry verify D:/WinGet/Manifests/d/DuckStudio/FufuTools/1.3.10/`
  - 测试 PR 清单：`sundry verify <PR链接>`

> [!NOTE]
> 1. **它只能获取 HEAD 分支没被删除的 PR 的清单**，如果 HEAD 分支被删除了，GitHub API 会响应 404 Not Found。
> 2. 它暂时**无法获取 `UpgradeCode`**。
