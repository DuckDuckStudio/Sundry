# sundry revert

![Sundry revert 命令展示图。该命令用于还原本地仓库的修改，如果 Sundry 在修改的某个过程中崩溃了，则可以使用此命令还原 Sundry 做的修改。](/command/revert.png)

- 别名：`还原`, `revert`
- 作用：**还原本地仓库的修改**，如果 Sundry 在修改的某个过程中崩溃了，则可以使用此命令还原 Sundry 做的修改。
- 用法：`sundry revert <仓库> <是否已提交> <是否丢弃>`
- 示例:
  - 还原所有仓库、未提交、丢弃：`sundry revert all n y`
  - 还原 winget-pkgs 仓库、已提交、丢弃：`sundry revert pkgs y y`
  - 还原 winget-tools 仓库、未提交、保留：`sundry revert tools n n`
