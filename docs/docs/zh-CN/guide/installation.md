# 安装

> [!TIP]
> 使用 Agent 安装，请添加该 SKILL：
> ```shell
> npx skills add "DuckDuckStudio/Sundry" --skill "install-sundry"
> ```

## Windows
可以前往 [GitHub Release](https://github.com/DuckDuckStudio/Sundry/releases) 页面下载安装程序或 zip/7z 归档。

或者使用 WinGet 获取：
```bash
winget install --id DuckStudio.Sundry --source winget --exact
```

## 其他系统
需要 [自己构建](#自己构建)，或者克隆仓库后直接使用 `uv run src/sundry.py <参数>` 运行。

## 自己构建
仓库下有一个适用于 Windows 的[构建工作流](https://github.com/DuckDuckStudio/Sundry/blob/main/.github/workflows/build.yaml)，你可以 fork 后直接运行，它会将结果上传为工件。

这里我们使用 [uv](https://docs.astral.sh/uv/) + [just](https://just.systems/man/zh/)：

```bash
just build
```

然后 `./Release` 下就是结果，简单吧。
