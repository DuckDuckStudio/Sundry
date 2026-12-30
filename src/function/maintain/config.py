import json
import os
import sys
from types import MappingProxyType
from typing import Any, Literal, cast

import requests
from catfood.constant import NO, YES
from catfood.exceptions.operation import OperationFailed, TryOtherMethods
from catfood.functions.print import MSHead
from colorama import Fore

from function.constant.paths import CONFIG_FILE_PATH

if sys.version_info < (3, 15):
    # https://docs.python.org/3.15/builtins/functions.html#sentinel
    # Sentinel == sentinel
    # 不知道你们是怎么了，一直报错。
    from typing_extensions import sentinel  # pylint: disable=redefined-builtin / W0622

UNSET = sentinel("UNSET")
"""
相关配置未设置，不要做进一步处理。
"""

type 所有配置项 = Literal[
    "$schema",
    "version",
    "debug",
    "paths.winget-pkgs", "paths.winget-tools",
    "repos.winget-pkgs", "repos.winget-tools",
    "git.retry_interval", "git.signature",
    "github.pr.maintainer_can_modify", "github.pr.mention_self_when_reviewer",
    "github.token",
    "tools.autoremove.open_in_browser",
    "tools.prune.remote.prune_merged_branches", "tools.prune.remote.prune_closed_branches",
    "tools.verify.show_warning_on_non-clean_windows",
    "cache.validate.schema",
    "i18n.lang"
]


class 配置信息:
    """
    存放有关 Sundry 配置文件（config.json）的信息。
    """

    @staticmethod
    def _freeze_config_dict(config_dict: dict[str, Any]) -> MappingProxyType[str, Any]:
        """
        将配置字典冻结为不可变的 :class:`MappingProxyType`。

        注意：这里使用映射代理来冻结字典，修改原始字典仍然会影响冻结后的字典。

        ```python
        d = {"x": "y"}
        fd = MappingProxyType(d)

        # 此时 fd 不可变
        # 但 d 依旧可变，修改 d 会影响 fd！
        ```

        Args:
            config_dict (dict[str, Any]): 需要冻结的配置字典。

        Returns:
            MappingProxyType[str, Any]: 冻结后的配置字典。
        """

        def _freeze_mapping(current_config_dict: dict[str, Any]) -> MappingProxyType[str, Any]:
            """
            递归地冻结嵌套的字典，将其转换为不可变的 MappingProxyType。

            Args:
                current_config_dict (dict[str, Any]): 当前要冻结的字典。

            Returns:
                MappingProxyType[str, Any]: 冻结后的字典。
            """
            return MappingProxyType({
                key: _freeze_mapping(cast(dict[str, Any], value)) if isinstance(value, dict) else value
                for key, value in current_config_dict.items()
            })

        return _freeze_mapping(config_dict)

    默认配置: MappingProxyType[str, Any] = _freeze_config_dict({
        "$schema": "https://duckduckstudio.github.io/Sundry/schema/config/1.4.json",
        "version": "1.4",
        "debug": False,
        "paths": {
            "winget-pkgs": None,
            "winget-tools": None
        },
        "repos": {
            "winget-pkgs": None,
            "winget-tools": None
        },
        "git": {
            "retry_interval": 50,
            "signature": None
        },
        "github": {
            "pr": {
                "maintainer_can_modify": False,
                "mention_self_when_reviewer": False
            },
            "token": "keyring",
        },
        "tools": {
            "autoremove": {
                "open_in_browser": False
            },
            "prune": {
                "remote": {
                    "prune_merged_branches": False,
                    "prune_closed_branches": False
                }
            },
            "verify": {
                "show_warning_on_non-clean_windows": False
            }
        },
        "cache": {
            "validate": {
                "schema": True
            }
        },
        "i18n": {
            "lang": "zh-cn"
        }
    })

    @classmethod
    def get_a_copy_of_the_default_config(cls) -> dict[str, Any]:
        """
        获取可独立修改的默认配置副本。

        Returns:
            dict[str, Any]: 可独立修改的 `配置信息.默认配置` 副本。
        """

        def _copy_mapping(current_config_dict: MappingProxyType[str, Any]) -> dict[str, Any]:
            return {
                key: _copy_mapping(cast(MappingProxyType[str, Any], value)) if isinstance(value, MappingProxyType) else value
                for key, value in current_config_dict.items()
            }

        return _copy_mapping(cls.默认配置)

    布尔值项 = (
        "debug",
        "github.pr.maintainer_can_modify", "github.pr.mention_self_when_reviewer",
        "tools.autoremove.open_in_browser",
        "tools.prune.remote.prune_merged_branches", "tools.prune.remote.prune_closed_branches",
        "tools.verify.show_warning_on_non-clean_windows",
        "cache.validate.schema"
    )

    nullable_items = (
        "github.token",
        "git.signature"
    )

    必填项 = (
        "paths.winget-pkgs",
        "repos.winget-pkgs"
    )

    未实现项 = (
        "tools.prune.remote.prune_merged_branches",
        "tools.prune.remote.prune_closed_branches",
        "tools.verify.show_warning_on_non-clean_windows",
        "i18n.lang",
    )

    最新版本: str = "1.4"

    所在位置: str = CONFIG_FILE_PATH
    """等同于 `from function.constant.paths import CONFIG_FILE_PATH`。"""


def 验证配置(配置项: 所有配置项 | str, 配置值: str | bool | int | UNSET) -> str | None:
    """
    验证指定的配置项和配置值的配对是否有效。

    无效原因作为返回值返回，不输出内容。

    Args:
        配置项: 指定的配置项。
        配置值: 指定的配置值。

    Returns:
        None: 该配置项和配置值的配对有效。
        str: 该配置项和配置值的配对无效，返回原因。
    """

    if not 配置项:
        return "未指定配置项"
    if isinstance(配置值, str) and (not 配置值):
        return "未指定配置值"

    if 配置项.startswith("paths.") and isinstance(配置值, str):
        配置值 = os.path.normpath(配置值)
        if not os.path.exists(配置值):
            return f"目录 {Fore.BLUE}{配置值}{Fore.RESET} 不存在"
        return None

    elif 配置项.startswith("repos.") and isinstance(配置值, str):
        parts = 配置值.split("/")
        if len(parts) == 2:
            owner, repo = parts
            api_url = f"https://api.github.com/repos/{owner}/{repo}"
            try:
                from function.constant.general import REQUEST_TIMEOUT

                response = requests.head(api_url, timeout=REQUEST_TIMEOUT)
                if response.status_code < 400:
                    return None
                elif response.status_code == 404:
                    return f"仓库 {Fore.BLUE}{配置值}{Fore.RESET} 不存在或没有权限访问"
                else:
                    return f"无法验证仓库，GitHub API 响应 {Fore.BLUE}{response.status_code}{Fore.RESET}"
            except requests.exceptions.RequestException as e:
                return f"无法验证仓库，GitHub API 请求失败：{e}"
        else:
            return "仓库格式不正确，应为 owner/repo 的格式"

    elif (配置项 in 配置信息.布尔值项) and (not isinstance(配置值, bool)):
        return f"应是布尔值，但实际是 {Fore.BLUE}{type(配置值)}{Fore.RESET}"

    elif (配置项 == "i18n.lang") and (配置值 not in ["zh-cn", "en-us"]):
        return f"不支持的语言 {Fore.BLUE}{配置值}{Fore.RESET}"

    elif (配置项 == "github.token") and (配置值 not in ("keyring", "glm", "komac", "env", UNSET)):
        return "未知的 Token 读取源"

    elif (配置项 == "git.signature") and (not (isinstance(配置值, bool) or (配置值 is UNSET))):
        return f"应是布尔值或 null，但实际是 {Fore.BLUE}{type(配置值)}{Fore.RESET}"

    elif (配置项 == "git.retry_interval") and (not isinstance(配置值, int)):
        return f"应是整数，但实际是 {Fore.BLUE}{type(配置值)}{Fore.RESET}"

    elif 配置项 == "version":
        if isinstance(配置值, str):
            if not (
               (len(配置值) == 3) and
               (配置值[0].isdigit()) and
               (配置值[1] == '.') and
               (配置值[2].isdigit())
            ):
                return "格式不正确，应是 x.y 的格式（其中 x、y 为一位非负整数）"

            if (
                (配置值[0] == '0') or
                ((配置值[0] == '1') and (int(配置值[2]) < 1))
            ):
                return "弃用的配置文件版本"

            return None
        else:
            return f"应是字符串，但实际是 {Fore.BLUE}{type(配置值)}{Fore.RESET}"

    else:
        return None


def 读取配置(配置项: 所有配置项 | str, 静默: bool = False) -> None | tuple[str, str] | str | bool | int | UNSET:
    """
    读取配置文件中指定的配置项，并返回经过转换和验证的配置值。

    Args:
        配置项: 需要读取的配置项。
        静默:
            是否不输出读取失败的原因。
            对于配置项 `debug`，一律启用静默。

    Returns:
        tuple[str, str] | str | bool | int | UNSET: 经过转换和验证的配置值。
        None: 读取失败。
    """

    if 配置项 == "debug":
        静默 = True

    try:
        配置值 = 读取配置项(配置项, 静默)

        if 配置值 is None:
            return None

        # 验证前就要转换
        if 配置项.startswith("paths."):
            if isinstance(配置值, str):
                配置值 = os.path.normpath(配置值)
            else:
                raise OperationFailed(f"配置值的类型不是 str (实际是{type(配置值)})")

        if 验证结果 := 验证配置(配置项, 配置值):
            raise OperationFailed(f"验证配置值失败: {Fore.RED}{验证结果}{Fore.RESET}")

        if 配置项.startswith("repos.") and isinstance(配置值, str):
            # 分隔 owner 和 repo
            try:
                owner, repo = 配置值.split("/")
                return owner, repo
            except Exception as e:
                raise OperationFailed(f"分割 owner 和 repo 失败\n{e}") from e
        else:
            # 直接返回
            return 配置值
    except OperationFailed as e:
        if not 静默:
            print(f"{MSHead.Error} 读取配置 {配置项} 失败: {Fore.RED}{e}{Fore.RESET}")
        return None


def 读取配置项(配置项: 所有配置项 | str, 静默: bool = False) -> str | bool | int | UNSET | None:
    """
    读取配置文件中指定的配置项，并直接原样返回配置值。

    Args:
        配置项: 需要读取的配置项。
        静默: 是否不输出读取失败的原因。

    Returns:
        str | bool | int | UNSET: 读取到的配置值。
        None: 读取失败。
    """

    if os.path.exists(配置信息.所在位置):
        try:
            键路径 = 配置项.split(".")
            with open(配置信息.所在位置, "r", encoding="utf-8") as f:
                配置数据 = json.load(f)
            当前字典 = 配置数据
            for 键 in 键路径[:-1]:
                当前字典 = 当前字典[键]
            最后键 = 键路径[-1]
            if 当前字典[最后键] is None:
                if 配置项 in 配置信息.nullable_items:
                    return UNSET
                else:
                    if not 静默:
                        print(f'{MSHead.Error} 读取配置文件失败:\n{Fore.RED}"{配置项}" 的值为空 (null){Fore.RESET}')
                        print(f"{MSHead.Message} 运行 sundry config {配置项} <值> 来修改配置文件中的值")
                    return None
            else:
                return 当前字典[最后键]
        except KeyError as e:
            if not 静默:
                print(f"{MSHead.Error} 读取配置文件失败:\n{Fore.RED}键 {e} 不存在{Fore.RESET}")
            return None
    else:
        if not 静默:
            print(f"{MSHead.Error} 配置文件不存在")
            print(f"{MSHead.Message} 运行 sundry config init 来初始化配置文件")
        return None


def 获取配置schema(版本: str) -> dict[str, Any] | None:
    """
    尝试从 GitHub 仓库和网站上获取指定版本的配置文件的 json schema。

    此函数会输出错误。

    Args:
        版本: 配置文件版本。

    Returns:
        dict[str, Any]: 该版本的配置文件的 json schema。
        None: 获取失败。
    """

    try:
        # NOTE 这里的导入不要放顶级，会出现循环导入
        from catfood.functions.github.api import get_github_file_content

        from tools.maintain.token import read_token

        print(f"{MSHead.Information} 尝试从 GitHub API 获取配置文件 schema ...")
        schema文件 = get_github_file_content("DuckDuckStudio/Sundry", f"docs/docs/public/schema/config/{版本}.json", read_token(silent=True))
        if not schema文件:
            raise TryOtherMethods("未获取到内容")
        print(f"{MSHead.Information} 获取配置文件 schema 成功")
        return json.loads(schema文件)
    except Exception as e:
        try:
            print(f"{MSHead.Warning} 获取配置文件 schema 失败 ({e})，通过 https://duckduckstudio.github.io/Sundry/schema/config/{版本}.json 重试...")
            from function.constant.general import REQUEST_TIMEOUT

            响应 = requests.get(f"https://duckduckstudio.github.io/Sundry/schema/config/{版本}.json", timeout=REQUEST_TIMEOUT)
            响应.raise_for_status()
            print(f"{MSHead.Information} 获取配置文件 schema 成功")
            return 响应.json()
        except Exception:
            return None


def 转换配置值(配置项: 所有配置项 | str, 配置值: str) -> str | bool | int | None:
    """
    尝试将输入的配置值转换为符合配置文件要求的格式，如 `y` → `true`。

    然后验证配置值是否有效。

    Args:
        配置项: 配置值对应的配置项。
        配置值: 用户输入的配置值。

    Returns:
        str | bool | int: 转换并验证后的配置值。

    Raises:
        OperationFailed: 无法转换或验证失败。附带带颜色的原因。
    """

    # TODO 这里需要明确哪些配置项的值会经过验证。

    if 配置项 in 配置信息.布尔值项:
        if 配置项.startswith("cache."):
            # 默认 True 的
            if 配置值 in NO:
                return False
            elif (not 配置值) or (配置值 in YES):
                return True
            else:
                raise OperationFailed(f"{Fore.BLUE}{配置值}{Fore.RED} 不能代表是或否，请使用 y / n")
        else:
            # 默认 False 的
            if 配置值 in YES:
                return True
            elif (not 配置值) or (配置值 in NO):
                return False
            else:
                raise OperationFailed(f"{Fore.BLUE}{配置值}{Fore.RED} 不能代表是或否，请使用 y / n")
    elif 配置项 in ("git.retry_interval"):
        if not 配置值:
            配置值 = "50"

        try:
            return int(配置值)
        except ValueError as e:
            raise OperationFailed("指定的配置值不是整数") from e
    elif 配置项.startswith("repos."):
        if "/" not in 配置值:
            配置值 = 配置值 + "/" + 配置项.removeprefix("repos.")
        elif 配置值.startswith("https://github.com/"):
            配置值 = 配置值.replace("https://github.com/", "").removesuffix(".git")
        # 继续接下来的“验证配置”步骤
    elif (配置项 in ("github.token", "git.signature")) and (配置值.lower() in ("null", "none")):
        # 这些配置项允许为 null
        return None
    elif (配置项 == "git.signature") and 配置值:
        if 配置值 in YES:
            return True
        elif 配置值 in NO:
            return False
        else:
            raise OperationFailed(f"{Fore.BLUE}{配置值}{Fore.RED} 不是有效配置值，请使用 y / n / null")

    # 默认值
    if not 配置值:
        # TODO 默认配置值不需要格式化和验证
        if 配置项 == "github.token":
            配置值 = "keyring"
        elif 配置项 == "git.signature":
            return None
        elif 配置项 == "i18n.lang":
            配置值 = "zh-cn"
        else:
            raise OperationFailed("指定的配置值为空，但该配置项没有默认值")

    # 格式化配置值
    if 配置项 in ("github.token", "i18n.lang"):
        配置值 = 配置值.lower()
    elif 配置项.startswith("paths."):
        配置值 = os.path.abspath(os.path.normpath(配置值.replace("~", os.path.expanduser("~"))))

    # 验证配置值
    if e := 验证配置(配置项, 配置值):
        raise OperationFailed(f"验证配置值失败: {e.replace(Fore.RESET, Fore.RED)}")
    else:
        return 配置值
