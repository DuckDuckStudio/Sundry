import json
import os
from types import MappingProxyType
from typing import Any

import jsonschema
import jsonschema.exceptions
import keyring.errors
from catfood.constant import NO, YES
from catfood.exceptions.operation import OperationFailed
from catfood.functions.files import open_file
from catfood.functions.print import MSHead
from colorama import Fore
from packaging.version import parse as parse_version
from pygments import highlight  # pyright: ignore[reportUnknownVariableType]
from pygments.formatters.terminal import TerminalFormatter
from pygments.lexers.data import JsonLexer  # pyright: ignore[reportMissingTypeStubs]

import tools.maintain.token
from function.maintain.config import (
    UNSET,
    获取配置schema,
    读取配置,
    读取配置项,
    转换配置值,
    配置信息,
)


def 获取用户输入(配置项: str) -> str | bool | int | None:
    """
    获取用户输入的配置值，并返回转换后的配置值。

    Args:
        配置项: 配置项的键路径

    Returns:
        转换后的配置值
    """

    提示消息映射: dict[str, str] = {
        # paths.*
        "paths.winget-pkgs": f"{MSHead.Question} 您的本地 winget-{Fore.YELLOW}pkgs{Fore.RESET} 仓库在哪里: ",
        "paths.winget-tools": f"{MSHead.Question} 您的本地 winget-{Fore.YELLOW}tools{Fore.RESET} 仓库在哪里: ",
        # repos.*
        "repos.winget-pkgs": f"{MSHead.Question} 您的远程 winget-{Fore.YELLOW}pkgs{Fore.RESET} 仓库是什么 (owner/winget-pkgs): ",
        "repos.winget-tools": f"{MSHead.Question} 您的远程 winget-{Fore.YELLOW}tools{Fore.RESET} 仓库是什么 (owner/winget-tools): ",
        # git.*
        "git.retry_interval": f"{MSHead.Question} 重试命令的间隔是? [间隔应为{Fore.GREEN}整数{Fore.RESET}，{Fore.RED}负数{Fore.RESET}为不重试，{Fore.YELLOW}零{Fore.RESET}为立即重试] (默认为{Fore.BLUE} 50 {Fore.RESET}秒): ",
        "git.signature": f"{MSHead.Question} 是否要为 Git 提交签名? [y/n/null] (默认为{Fore.BLUE}null{Fore.RESET}，不向 Git 添加参数控制是否对提交签名): ",
        # github.pr.*
        "github.pr.maintainer_can_modify": f"{MSHead.Question} 是否允许维护者修改您的 PR 内容? (默认为{Fore.YELLOW}否{Fore.RESET}): ",
        "github.pr.mention_self_when_reviewer": f"{MSHead.Question} 创建 PR 时，如果自己是包修改的审查者，是否在 PR 中请求自己审查? (默认为{Fore.YELLOW}否{Fore.RESET}): ",
        # github.token
        "github.token": f"{MSHead.Question} 我该从哪里读取 GitHub Token? [{Fore.GREEN}keyring(默认){Fore.RESET}, {Fore.BLUE}null(不使用Token){Fore.RESET}, 环境变量 GITHUB_TOKEN (env), komac, {Fore.BLACK}glm(已弃用，不推荐){Fore.RESET}]: ",
        # tools.autoremove.*
        "tools.autoremove.open_in_browser": f"{MSHead.Question} 在自动移除 (autoremove) 时，是否要在浏览器中打开清单中的安装程序链接 (InstallerUrl) 以供检查? (默认为{Fore.YELLOW}否{Fore.RESET}): ",
        # tools.prune.*
        "tools.prune.remote.prune_merged_branches": f"{MSHead.Question} prune 时清理远程中{Fore.YELLOW}已合并{Fore.RESET}的 PR 的分支? (默认为{Fore.YELLOW}否{Fore.RESET}): ",
        "tools.prune.remote.prune_closed_branches": f"{MSHead.Question} prune 时清理远程中{Fore.YELLOW}已关闭{Fore.RESET}的 PR 的分支? (默认为{Fore.YELLOW}否{Fore.RESET}): ",
        # tools.verify.*
        "tools.verify.show_warning_on_non-clean_windows": f"{MSHead.Question} 在非干净的 Windows 上验证时显示警告? (默认为{Fore.YELLOW}否{Fore.RESET}): ",
        # i18n.*
        "i18n.lang": f"{MSHead.Question} 你希望 Sundry 使用哪种语言运行? [{Fore.GREEN}zh-CN(默认){Fore.RESET}, en-US]: ",
        # cache.*
        "cache.validate.schema": f"{MSHead.Question} 在 sundry validate 时是否缓存下载的清单架构 (schema)? (默认为{Fore.GREEN}是{Fore.RESET}): "
    }

    if 配置项 in 提示消息映射:
        提示消息 = 提示消息映射[配置项]
    else:
        提示消息 = f"{MSHead.Question} 请输入 {配置项} 的值: "

    # 给自己的兜底
    if not 提示消息.endswith(" "):
        if 读取配置("debug", 静默=True):
            print(f"{MSHead.InternalWarning} 配置项 {Fore.BLUE}{配置项}{Fore.RESET} 的提示消息未以空格结尾")
        提示消息 += " "

    while True:
        配置值 = input(提示消息).strip()
        try:
            配置值 = 转换配置值(配置项, 配置值)

            if (配置项 == "github.token") and (配置值 == "keyring"):
                try:
                    if (not tools.maintain.token.read_token_from(source="keyring")) and tools.maintain.token.set_token():
                        continue
                except keyring.errors.KeyringError as e:
                    print(f"{MSHead.Error} 从 keyring 读取已设置的 GitHub Token 失败：{Fore.RED}{e}{Fore.RESET}")
                    continue

            return 配置值
        except OperationFailed as e:
            print(f"{MSHead.Error} 无法转换配置值: {Fore.RED}{e}{Fore.RESET}")

def 初始化配置文件() -> int:
    """
    `sundry config init` 的实现函数，用于初始化配置文件。

    Returns:
        退出代码
    """

    if not os.path.exists(配置信息.所在位置) or (input(f"{MSHead.Warning} 已经存在了一份配置文件，要覆盖它吗? (默认为{Fore.GREEN}是{Fore.RESET}): ").lower() not in NO):
        默认配置: dict[str, Any] = 配置信息.get_a_copy_of_the_default_config()

        # 递归函数用于获取嵌套配置输入
        def 递归获取输入(配置字典: dict[str, Any], 当前路径: str = "") -> None:
            for k, v in 配置字典.items():
                新路径: str = 当前路径 + "." + k if 当前路径 else k
                v: dict[str, Any] | str | bool
                if isinstance(v, dict):
                    递归获取输入(v, 新路径)
                else:
                    if 新路径 in 配置信息.未实现项:
                        continue
                    配置字典[k] = 获取用户输入(新路径)

        for 键 in ("paths", "repos"):
            # 必须要用户给的配置项
            默认配置[键]["winget-pkgs"] = 获取用户输入(f"{键}.winget-pkgs")

        if input(f"{MSHead.OptionalQuestion} 继续设置其他配置项? (默认为{Fore.YELLOW}否{Fore.RESET}): ").lower() in YES:
            for 键 in list(默认配置.keys()):
                if 键 in (
                    # NOTE: 这里只能跳过顶级键，如 debug, version 等，
                    # NOTE: 如果需要跳过具体配置，请在 递归获取输入 函数中判断。
                    "$schema", "version", "debug",  # 不需要询问用户，直接用默认值
                    "paths", "repos", "cache",  # 别的地方问过了
                ):
                    continue
                递归获取输入(默认配置[键], 键)

            if input(f"{MSHead.Question} 是否修改缓存配置? (默认为{Fore.YELLOW}否{Fore.RESET}): ").lower() in YES:
                递归获取输入(默认配置["cache"], "cache")

            if input(f"{MSHead.OptionalQuestion} 是否使用 ({Fore.YELLOW}将在未来弃用的{Fore.RESET}) sundry ignore? (默认为{Fore.YELLOW}否{Fore.RESET}): ").lower() in YES:
                for 键 in ("paths", "repos"):
                    默认配置[键]["winget-tools"] = 获取用户输入(f"{键}.winget-tools")

        if not os.path.exists(os.path.dirname(配置信息.所在位置)):
            os.makedirs(os.path.dirname(配置信息.所在位置), exist_ok=True)

        with open(配置信息.所在位置, "w", encoding="utf-8") as f:
            json.dump(默认配置, f, indent=4, ensure_ascii=False)

        print(f"{MSHead.Success} 成功初始化配置文件")
        return 0
    else:
        print(f"\n{MSHead.Error} 操作取消")
        return 1

def 展示配置文件() -> int:
    """
    `sundry config show` 的实现函数，用于展示当前的配置文件内容。

    Returns:
        退出代码
    """

    if os.path.exists(配置信息.所在位置):
        try:
            print(f"{MSHead.Hint} 前往 https://duckduckstudio.github.io/Sundry/config/ 了解配置项的含义")
            with open(配置信息.所在位置, "r", encoding="utf-8") as f:
                配置数据 = json.load(f)
            print(highlight(json.dumps(配置数据, indent=4, ensure_ascii=False), JsonLexer(), TerminalFormatter())) # pyright: ignore[reportUnknownArgumentType]
            return 0
        except json.decoder.JSONDecodeError as e:
            print(f"{MSHead.Error} 读取配置文件失败，配置文件不是有效的 json 字段:\n{Fore.RED}{e}{Fore.RESET}")
            print(f"{MSHead.Hint} 请{Fore.YELLOW}考虑{Fore.RESET}运行 sundry config init 来覆盖现有的配置文件")
            return 1
        except Exception as e:
            print(f"{MSHead.Error} 读取配置文件失败:\n{Fore.RED}{e}{Fore.RESET}")
            return 1
    else:
        print(f"{MSHead.Error} 配置文件不存在")
        print(f"{MSHead.Hint} 运行 sundry config init 来初始化配置文件")
        return 1

def 修改配置项(配置项: str, 值: str) -> int:
    """
    `sundry config <配置项> <值>` 的实现函数，用于修改配置文件中的某个配置项的值。

    Args:
        配置项: 配置项的键路径
        值: 配置项的新值

    Returns:
        退出代码
    """

    if 配置项 in ("$schema", "version"):
        print(f"{MSHead.Warning} 理论上你不应该修改配置项 {配置项} 的值")

    if os.path.exists(配置信息.所在位置):
        try:
            with open(配置信息.所在位置, "r", encoding="utf-8") as f:
                配置数据 = json.load(f)

            键路径列表 = 配置项.split(".")
            默认配置项 = 配置信息.默认配置  # 这里没有修改，不用复制

            for 键 in 键路径列表:
                if (
                    (not isinstance(默认配置项, MappingProxyType))  # 没有更深的嵌套字典了
                    or (键 not in 默认配置项)  # 或当前字典中没有该键
                ):
                    raise KeyError(配置项)
                # 如果你使用 Pylance（不是 Pyright），
                # 可以删掉下面的禁用注释来看看运气，
                # 如果运气好推断出来是 Any 就不会报错，
                # 如果推断出来是 Any | Any 或 Any | Unknown 就会报错。
                # 输入一些内容以刷新运气，祝你好运。
                默认配置项 = 默认配置项[键]  # pyright: ignore[reportUnknownVariableType]
            if isinstance(默认配置项, MappingProxyType):
                print(f"{MSHead.Error} {Fore.BLUE}{配置项}{Fore.RESET} 是一个分类，而不是一个配置项。")
                return 1
            del 默认配置项

            当前字典 = 配置数据
            for 键 in 键路径列表[:-1]:
                if 键 not in 当前字典:
                    当前字典[键] = {}
                if not isinstance(当前字典[键], dict):
                    # TODO 专门说明当前配置文件中有一个分类被覆盖成了一个配置项，导致无法修改的情况
                    raise KeyError(配置项)
                当前字典 = 当前字典[键]
            最后键 = 键路径列表[-1]

            配置值 = 转换配置值(配置项, 值)
            当前字典[最后键] = 配置值

            with open(配置信息.所在位置, "w", encoding="utf-8") as f:
                json.dump(配置数据, f, indent=4, ensure_ascii=False)

            print(f"{MSHead.Success} 成功更新 {Fore.BLUE}{配置项}{Fore.RESET} 为 {Fore.BLUE}{配置值}{Fore.RESET}")
            return 0
        except json.decoder.JSONDecodeError as e:
            print(f"{MSHead.Error} 读取配置文件失败，配置文件不是有效的 json 字段:\n{Fore.RED}{e}{Fore.RESET}")
            print(f"{MSHead.Hint} 请{Fore.YELLOW}考虑{Fore.RESET}运行 sundry config init 来覆盖现有的配置文件")
            return 1
        except KeyError:
            print(f"{MSHead.Error} 未知的配置项 {Fore.BLUE}{配置项}{Fore.RESET}")
            print(f"{MSHead.Hint} 请{Fore.YELLOW}考虑{Fore.RESET}运行 sundry config init 来覆盖现有的配置文件，或通过 sundry config update 更新配置文件")
            return 1
        except Exception as e:
            print(f"{MSHead.Error} 更新配置失败：{Fore.RED}{e}{Fore.RESET}")
            return 1
    else:
        print(f"{MSHead.Error} 配置文件不存在")
        print(f"{MSHead.Hint} 运行 sundry config init 来初始化配置文件")
        return 1

def 更新配置文件() -> int:
    """
    尝试将旧的配置文件更新至最新版本的格式，旧配置缺失的键的值使用默认值。

    Returns:
        退出代码
    """

    if not os.path.exists(配置信息.所在位置):
        print(f"{MSHead.Error} 配置文件不存在")
        print(f"{MSHead.Hint} 运行 sundry config init 来初始化配置文件")
        return 1

    try:
        try:
            当前配置版本 = 读取配置("version")
            if not isinstance(当前配置版本, str):
                raise OperationFailed

            if schema := 获取配置schema(当前配置版本):
                with open(配置信息.所在位置, "r", encoding="utf-8") as f:
                    jsonschema.validate(json.load(f), schema)
            else:
                print(f"{MSHead.Warning} 未能获取到当前配置版本的 schema，跳过验证")
        except jsonschema.exceptions.ValidationError as e:
            print(f"{MSHead.Error} 当前的配置文件似乎无效: {Fore.RED}{e}{Fore.RESET}")
            raise OperationFailed from e
    except OperationFailed:
        print(f"{MSHead.Hint} 请{Fore.YELLOW}考虑{Fore.RESET}运行 {Fore.BLUE}sundry config init{Fore.RESET} 来覆盖现有的配置文件")
        return 1

    if parse_version(当前配置版本) < parse_version(配置信息.最新版本):
        print(f"{MSHead.Information} 看起来当前的配置文件需要更新 ({Fore.RED}{当前配置版本}{Fore.RESET} -> {Fore.GREEN}{配置信息.最新版本}{Fore.RESET})，正在尝试自动更新...")
    else:
        print(f"{MSHead.Message} 看起来当前的配置文件已经是最新的了")
        return 0

    try:
        新配置数据 = 配置信息.get_a_copy_of_the_default_config()

        def 递归获取配置值(配置字典: dict[str, Any], 当前路径: str="") -> None:
            for 键, 值 in 配置字典.items():
                新路径: str = 当前路径 + "." + 键 if 当前路径 else 键
                值: dict[str, Any] | str | bool
                if isinstance(值, dict):
                    递归获取配置值(值, 新路径)
                else:
                    if not any(新路径.startswith(跳过键) for 跳过键 in (
                        "$schema", "version", # 不需要从旧配置同步，直接用默认值
                    )):
                        配置值 = 读取配置项(新路径, 静默=True)

                        if (配置值 is None):
                            if (新路径 in 配置信息.必填项):
                                配置字典[键] = 获取用户输入(新路径)

                            # 不是必填项且旧配置中没有，则使用默认值
                        else:
                            if 配置值 is UNSET:
                                配置字典[键] = None
                            else:
                                配置字典[键] = 配置值

        递归获取配置值(新配置数据)

        with open(配置信息.所在位置, "w", encoding="utf-8") as f:
            json.dump(新配置数据, f, indent=4, ensure_ascii=False)

        print(f"{MSHead.Success} 成功更新配置文件 {Fore.RED}{当前配置版本}{Fore.RESET} -> {Fore.GREEN}{配置信息.最新版本}{Fore.RESET}")
        return 0
    except json.decoder.JSONDecodeError as e:
        print(f"{MSHead.Error} 更新配置文件失败，现有配置文件不是有效的 json 字段:\n{Fore.RED}{e}{Fore.RESET}")
        print(f"{MSHead.Hint} 请{Fore.YELLOW}考虑{Fore.RESET}运行 sundry config init 来覆盖现有的配置文件")
        return 1
    except Exception as e:
        print(f"{MSHead.Error} 更新配置文件失败:\n{Fore.RED}{e}{Fore.RESET}")
        print(f"{MSHead.Hint} 请{Fore.YELLOW}考虑{Fore.RESET}运行 sundry config init 来覆盖现有的配置文件")
        return 1

def main(args: list[str]) -> int:
    """
    `sundry config` 命令的入口函数，根据传入的参数执行相应的操作。

    Args:
        args: 参数列表

    Returns:
        退出代码
    """

    try:
        if not args:
            print(f"{MSHead.Error} 缺少参数")
            print(f"{MSHead.Hint} 运行 sundry --help 来获取命令帮助")
            return 1

        if args[0] == "init":
            return 初始化配置文件()
        elif args[0] == "show":
            return 展示配置文件()
        elif args[0] in ["update", "更新", "upgrade"]:
            return 更新配置文件()
        elif args[0] in ["编辑", "edit", "打开", "open"]:
            print(f"{MSHead.Information} 配置文件 config.json 位于 {配置信息.所在位置}")
            print(f"{MSHead.Information} 尝试打开配置文件 config.json ...")
            return open_file(配置信息.所在位置)
        elif args[0] == "token":
            return tools.maintain.token.main(args[1] if len(args) > 1 else "")
        elif len(args) == 2:
            return 修改配置项(args[0], args[1])
        else:
            print(f"{MSHead.Error} 无效的操作: {args[0]}")
            print(f"{MSHead.Hint} 运行 sundry --help 来获取命令帮助")
            return 1
    except KeyboardInterrupt:
        print(f"\n{MSHead.Error} 操作取消")
        return 1
