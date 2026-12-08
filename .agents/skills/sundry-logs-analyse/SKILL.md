---
name: sundry-logs-analyse
description: 查找提交到 winget-pkgs 上的 PR 的验证失败原因时使用。
---

# winget-pkgs 验证日志分析

使用该 SKILL 来分析提交到 microsoft/winget-pkgs 的拉取请求的验证日志。

## 使用 Sundry 分析

使用 `sundry logs-analyse` 命令来分析日志：

```shell
sundry logs-analyse <PR编号> --no-keep-logs
```

如果没有找到可能的问题，请启用详细输出：

```shell
sundry logs-analyse <PR编号> --detailed --no-keep-logs
```

如果还是没有找到可能的问题，请考虑保留日志自行分析：

```shell
# 这会直接用文件资源管理器直接打开该目录展示给用户
sundry logs-analyse <PR编号> --keep-logs
```

下载的日志文件存放在 `%TEMP%\Sundry\ValidationLogs\WinGetSvc-Validation-<PR编号>-<第n次运行>-artifacts` 中，具体目录参见输出。

## 标识

| 标识       | 是什么                | 什么时候应该看                |
|------------|----------------------|------------------------------|
| Screenshot | 验证管道提供的错误截图 | Validation-Unattended-Failed |
| Analysis   | 一般日志信息          | Validation-Installation-Error、Validation-Shell-Execute 等安装过程中遇到的问题 |
| ExeRunInfo | 验证管道的工件 `ValidationResult.zip` 中的 `InstallationVerification_Result.json` 中有关可执行文件运行的信息 | Validation-Executable-Error |

## 退出代码

你还可以使用 Microsoft Error Lookup Tool 来查找退出代码的含义：

```shell
winget install --id Microsoft.Err -s winget -e

err "<退出代码>"
```

## GitHub Token

`sundry logs-analyse` 命令并**不是必须**设置 GitHub Token，但经过身份验证的请求可以获得更高的速率限制。
遇到速率限制时，_可以_ 让用户使用 `sundry config token set` 命令设置 GitHub Token，然后使用 `sundry config github.token keyring` 命令指定读取源。
无视在未设置 Token 时的读取失败输出。

## 参考资料

- [Sundry logs-analyse 命令文档](https://duckduckstudio.github.io/Sundry/command/logs-analyse.html)
- [WinGet 的一些参考信息](https://duckduckstudio.github.io/Articles/信息速查/终端/WinGet/参考信息)
- [WinGet Package Validation: Common Failure Labels and How to Fix Them](https://github.com/microsoft/winget-pkgs/blob/master/doc/ValidationFailureGuide.md)
