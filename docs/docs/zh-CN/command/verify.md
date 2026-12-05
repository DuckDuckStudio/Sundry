# sundry verify

![Sundry verify 命令展示图。该命令用于测试本地或 PR 上的清单的安装和卸载，并获取注册表变更。](/command/verify.png)

## 别名

`verify`, `验证`。

## 用途

测试本地或 PR 上的清单的安装和卸载，并获取注册表条目变更。

## 用法

### 清单来源

本地仓库清单：

```bash
sundry verify "<包标识符>" "<包版本>"
```

指定清单文件夹：
```bash
sundry verify "<清单文件夹路径>"
```

拉取请求（PR）：
```bash
sundry verify "<PR编号或链接>"
```

### 可选配置参数

是否在测试完安装后继续测试卸载：
```bash
sundry verify ... --no-verify-uninstall # 不继续测试卸载
sundry verify ... --verify-uninstall # 继续测试卸载
sundry verify ... # 默认会在测试完安装后询问
```

## 注意事项
1. **它只能获取 HEAD 分支没被删除的 PR 的清单**，如果 HEAD 分支被删除了，GitHub API 会响应 404 Not Found。
2. 它暂时**无法获取 `UpgradeCode`**。
