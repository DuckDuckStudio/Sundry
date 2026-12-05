import sys

import ajaw
from catfood.functions.print import MSHead
from colorama import init

from function.constant.general import SUNDRY_VERSION
from function.constant.paths import SUNDRY_LOCATION


def main() -> int:
    init(autoreset=True)
    ajaw.load_translations()

    try:
        tool = sys.argv[1].lower()
        args = sys.argv[2:]
    except IndexError:
        tool = "help"
        args = []

    # fmt: off
    if (sys.platform != "win32") and (
        tool in (
            # 不可用原因请见 https://duckduckstudio.github.io/Sundry/command/support_on_other_systems.html
            "移除", "remove", "自动移除", "autoremove",
            "单改", "单修改", "modify", "hash-update",
            "verify", "test", "验证", "测试", "reg",
        )
    ):
        print(f"{MSHead.Error} 该操作仅可在 Windows 上运行")
        return 1
    # fmt: on

    # 开源的
    if tool in ("移除", "remove"):
        from tools import remove

        return remove.main(args)
    elif tool in ("自动移除", "autoremove"):
        from tools import autoremove

        return autoremove.main(args)
    elif tool in ("单改", "单修改", "modify"):
        from tools import modify

        return modify.main(args)
    elif tool in ("忽略", "检查忽略", "ignore"):
        from tools import ignore

        return ignore.main(args)
    elif tool in ("sync", "同步", "synchronize", "sync-fork"):
        from tools import sync

        return sync.main()
    elif tool == "prune":
        from tools import prune

        return prune.main()
    elif tool == "cat":
        from tools import cat

        return cat.main(args)
    elif tool == "reg":
        from tools import reg

        return reg.main(args)
    elif tool == "repr":
        import tools.repr

        return tools.repr.main(args)
    elif tool in (
        "日志分析",
        "logs-analyse",
        "log-analyse",
        "logs_analyse",
        "logs",
        "log",
    ):
        from tools import logsAnalyse

        return logsAnalyse.main(args)
    elif tool in ("verify", "验证"):
        from tools import verify

        return verify.main(args)
    # 维护
    elif tool in ("config", "配置"):
        from tools.maintain import config

        return config.main(args)
    elif tool in ("还原", "revert"):
        from tools.maintain import revert

        return revert.main(args)
    elif tool in ("fun"):
        print(
            f"{MSHead.Warning} sundry fun 已于 Sundry 2.0.0 弃用，请改用 fcm (https://github.com/DuckDuckStudio/fcm)"
        )
        from tools.maintain import fun

        return fun.main(args)  # pyright: ignore[reportDeprecated]  # ty: ignore[deprecated]
    elif tool in ("清理", "cleanup", "clean"):
        from tools.maintain import cleanup

        arg = args[0] if args else ""
        return cleanup.main(arg)  # 仅接受单个 str 参数
    # 其他
    elif tool in ("ver", "版本", "version", "--version", "--ver", "-v"):
        print("Sundry by 鸭鸭「カモ」")
        print(f"版本: {SUNDRY_VERSION}")
        print(f"安装在: {SUNDRY_LOCATION}")
        return 0
    else:
        # fmt: off
        print("Sundry 使用帮助")
        print("    移除包版本:")
        print("        指定版本: sundry remove <包标识符> <包版本> [跳过检查(只接受true)/理由(默认为GitHub Action中返回404)]")
        print("        自动检查: sundry autoremove <包标识符> [是否跳过检查]")
        print("    单版本辅助修改: sundry modify <包标识符> <版本> [理由/解决的议题] (单改)")
        print("    分析验证日志: sundry logs-analyse <PR链接/PR编号/检查链接> [-h] [--detailed] [--keep-logs | --no-keep-logs]")
        print("    清单验证:")
        print("        测试清单: sundry verify ... [--(no-)verify-uninstall]")
        print("        参数：")
        print("            指定清单路径：... <清单路径>")
        print("            指定包标识符和版本：... <包标识符> <包版本>")
        print("            指定 PR 链接：... https://github.com/microsoft/winget-pkgs/pull/<PR编号>")
        print("            指定 PR 编号：... <PR编号>")
        print("    winget-tools 检查忽略: sundry ignore <add/remove/edit/list> [忽略字段] [理由]")
        print("    其他辅助命令:")
        print("        查看清单: sundry cat <包标识符> <版本> [清单类型] [区域设置(如果是locale类型)]")
        print("        查找安装程序注册表条目: sundry reg <关键词>")
        print("        同步本地: sundry sync")
        print("        清理远程已删除分支: sundry prune")
        print("        格式化字符串: sundry repr <文件路径/文本内容> [编码(默认 UTF-8)]")
        print("    维护:")
        print("        配置:")
        print("            初始化: sundry config init")
        print("            显示当前配置: sundry config show")
        print("            修改值: sundry config <条目> <值>")
        print("            更新配置文件: sundry config update")
        print("            设置 GitHub Token: sundry config token <set/remove>")
        print("        还原本地仓库修改: sundry revert <仓库> <是否已提交> <是否丢弃>")
        print("        清理产生的文件: sundry cleanup <工具名>")
        print("        （已弃用，请改用 fcm）fun.txt: sundry fun <random/list/edit/add/remove/import> [参数...]")
        print("    其他 Sundry 命令:")
        print("        查看版本: sundry ver")
        print("        查看帮助: sundry help")
        # fmt: on

        return 0


if __name__ == "__main__":
    sys.exit(main())
