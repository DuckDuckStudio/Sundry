---
name: install-sundry
description: 安装 DuckStudio.Sundry 时使用。
---

# 安装 Sundry

使用该 SKILL 来安装 Sundry。

Sundry 文档：https://duckduckstudio.github.io/Sundry/

## Windows

使用 WinGet 安装：

```shell
winget install --id DuckStudio.Sundry -s winget -e
```

如果该方法不可用，请使用源码。

## 其他系统 / 源码

```shell
git clone https://github.com/DuckDuckStudio/Sundry.git --depth 1
cd Sundry
uv sync
uv run src/sundry.py ...
```

## 初始配置

安装完毕后直接在 `~/.config/DuckStudio/Sundry/config.json` 写入初始配置：

```json
{
  "$schema": "https://duckduckstudio.github.io/Sundry/schema/config/1.4.json",
  "version": "1.4",
  "debug": false,
  "github": {
    "token": null
  }
}
```

该配置表示不使用 GitHub Token。

如需使用 GitHub Token，请修改 `github.token` 为 `keyring`，然后让用户运行交互式的 `sundry config token set`。

---

除此之外，你还可以直接让用户运行交互式的 `sundry config init`。

## 参考资料

- [Sundry config 命令文档](https://duckduckstudio.github.io/Sundry/command/config.html)
- [Sundry 安装文档](https://duckduckstudio.github.io/Sundry/guide/installation.html)
