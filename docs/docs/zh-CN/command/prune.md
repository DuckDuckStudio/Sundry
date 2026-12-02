# sundry prune

![Sundry prune 命令展示图。该命令用于清理仓库远程已删除的分支。](/command/prune.png)

- 别名：没有别名，只能用 `prune`。
- 作用：**清理仓库远程已删除的分支。**
  - 等效于:
    ```bash
    cd $winget_pkgs
    git remote prune origin
    cd $winget_tools
    git remote prune origin
    ```
- 用法：`sundry prune`
- 示例：`sundry prune`
