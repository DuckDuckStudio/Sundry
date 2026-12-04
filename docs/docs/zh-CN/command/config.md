# sundry config

![Sundry config 命令展示图。该命令用于管理 Sundry 配置。](/command/config.png)

## 别名

`config`、`配置`。

## 用途

管理 Sundry 配置。

## 用法
### 管理配置文件

初始化配置文件：
```bash
sundry config init
```

显示当前配置：
```bash
sundry config show
```

打开配置文件以供手动编辑：
```bash
sundry config edit
```

修改配置项的值：
```bash
sundry config "<配置项>" "<配置值>"
```

更新配置文件：
```bash
sundry config update
```

### 管理 GitHub Token

设置 GitHub Token：
```bash
sundry config token set
```

移除设置的 GitHub Token：
```bash
sundry config token remove
```

## 了解更多

有关配置文件的更多信息，请参阅[配置文件文档](/config/)。
