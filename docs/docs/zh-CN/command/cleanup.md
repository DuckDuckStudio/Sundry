# sundry cleanup

![Sundry cleanup 命令展示图。该命令用于清理 Sundry 的各个工具运行时产生的文件。](/command/cleanup.png)

- 别名：`清理`, `cleanup`, `clean`
- 作用：**清理 Sundry 的各个工具运行时产生的文件。**
- 用法：`sundry cleanup <工具名>`
  - 除了工具名外，您还可以使用 `all` / `aec` 这些特殊标识来清理某部分的文件。有关这些特殊标识的说明请见下方的示例。
- 示例:
  - 清理所有：`sundry cleanup all`
  - 清理除缓存外所有：`sundry cleanup` (等效于 `sundry cleanup aec`)
  - 清理指定工具：`sundry cleanup logs-analyse`
