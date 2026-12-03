# sundry repr

![Sundry repr 命令展示图。该命令用于显示字符串的真面目，就像\n那种。](/command/repr.png)

- 别名：没有别名，只能用 `repr`。
- 作用：等效于 Python 的 `repr()`，用于获取字符串真实的样子。
- 用法：`sundry repr <文件路径/文本内容> [编码(默认 UTF-8)]`
- 示例:
  - 文本:
    ```pwsh
    sundry repr "第一行
    第二行"
    ```
  - 文件：`sundry repr "D:/文件路径/文件.txt"`
  - 指定编码：`sundry repr "D:/文件路径/文件.txt" "gbk"`
