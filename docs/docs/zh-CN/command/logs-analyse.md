# sundry logs-analyse

![Sundry logs-analyse 命令展示图。该命令用于分析验证日志，自动查找哪里失败了。](/command/logs-analyse.png)

> [!TIP]
> 使用 Agent，请[安装 Sundry](/guide/installation) 后添加该 SKILL：
> ```shell
> npx skills add "DuckDuckStudio/Sundry" --skill "sundry-logs-analyse"
> ```

> [!NOTE]
> [自 2026 年 8 月 10 日起，验证改为通过 GitHub App 进行](https://github.com/microsoft/winget-pkgs/issues/263724)，原先通过 ADO 进行的方式已弃用。
>
> Sundry 自版本 1.9.0 起不再支持分析 ADO 验证的日志，如果你需要分析 ADO 验证的日志，请使用 Sundry 的旧版本。

- 别名：`日志分析`, `logs-analyse`, `log-analyse`, `logs_analyse`, `logs`, `log`
- 作用：**分析 [验证日志](https://duckduckstudio.github.io/Articles/信息速查/终端/WinGet/参考信息.html#验证管道日志在哪看)，自动查找具体哪里失败了。**
- 用法：`sundry logs-analyse <PR 编号/PR 链接/检查链接> [-h] [--detailed] [--keep-logs | --no-keep-logs]`
  - 使用 `sundry logs-analyse -h` 查看此命令的帮助信息
- 示例:
  - 基本：`sundry logs-analyse "https://github.com/microsoft/winget-pkgs/pull/422513"`
  - 是否显示一般信息
    - 不显示一般信息：默认，不需要传递额外参数。
    - 显示一般信息：`sundry logs-analyse "422513" --detailed`
  - 是否保留下载的日志文件
    - 默认：在分析后询问是否保留，需要用户输入
    - 保留下载的日志文件：`sundry logs-analyse "422513" --keep-logs`
    - 不保留下载的日志文件：`sundry logs-analyse "422513" --no-keep-logs`

## 下载日志文件时响应 404 可能是什么情况？

1. 验证还在运行
2. 日志已过期
3. 验证流程没有提供日志工件

## 分析结果前面的标识是什么意思？

| 标识 | 是什么 | 什么时候应该看 |
|-----|-----|-----|
| Screenshot | 验证管道提供的错误截图 | Validation-Unattended-Failed |
| Analysis | 一般日志信息 | Validation-Installation-Error、Validation-Shell-Execute 等安装过程中遇到的问题 |
| ExeRunInfo | 验证管道的工件 `ValidationResult.zip` 中的 `InstallationVerification_Result.json` 中有关可执行文件运行的信息 | Validation-Executable-Error |

## 日志分析结果（Analysis）的颜色代表什么？

| 颜色 | 啥意思 |
|-----|-----|
| <span style="color: green;">绿色</span> | 验证流程的已知问题 |
| <span style="color: yellow;">黄色</span> | 很大可能是你的 PR 遇到的问题 |
| <span style="color: red;">红色</span> | 一些其他可能的问题 |
| 默认颜色 | 一般信息，默认不显示 |
