"""
GitHub Token 管理。
"""

import os
from getpass import getpass
from typing import Literal

import keyring
import keyring.errors
from catfood.exceptions.operation import OperationFailed
from catfood.functions.print import MSHead
from colorama import Fore

from function.maintain.config import DO_NOT_USE, 读取配置


def main(operation: str) -> Literal[0, 1]:
    """
    `sundry config token` 命令的入口函数。

    此函数本质上就是一个中转站，如果你知道具体的操作，可以直接调用 `set_token()` 或 `remove_token()` 函数。

    Args:
        operation: "set" 设置 Token，"remove" 移除设置的 Token，其他未知输入返回 `1`。

    Returns:
        Literal[0, 1]: 退出代码。
    """

    match operation:
        case "set":
            return set_token()
        case "remove":
            return remove_token()
        case "":
            print(f"{MSHead.Error} 请告诉我你要做什么")
            return 1
        case _:
            print(f"{MSHead.Error} 未知的操作")
            return 1


def remove_token() -> Literal[0, 1]:
    """
    `sundry config token remove` 的实现，移除已设置的 Token。

    Returns:
        Literal[0, 1]: 退出代码。
    """

    try:
        keyring.delete_password(
            service_name="DuckStudio.Sundry-GitHubToken", username="GitHubToken"
        )
        print(f"{MSHead.Success} 成功移除设置的 Token")
        return 0
    except keyring.errors.PasswordDeleteError:
        print(f"{MSHead.Warning} 没有找到已设置的 Token")
        return 0
    except keyring.errors.KeyringError as e:
        print(f"{MSHead.Error} 移除 Token 时发生异常: ({type(e)}) {e}")
        return 1


def set_token() -> Literal[0, 1]:
    """
    `sundry config token set` 的实现，交互式设置 Token。

    Returns:
        Literal[0, 1]: 退出代码。
    """

    token = getpass("请粘贴 Token: ")
    if not token.startswith(("ghp_", "github_pat_")):
        print(
            f'{MSHead.Error} Token 格式不正确，GitHub Token 应以 "ghp_" 或 "github_pat_" 开头。'
        )
        return 1

    try:
        keyring.set_password(
            service_name="DuckStudio.Sundry-GitHubToken",
            username="GitHubToken",
            password=token,
        )
        del token
        print(f"{MSHead.Success} 成功设置 Token")
        return 0
    except keyring.errors.KeyringError as e:
        print(f"{MSHead.Error} 设置 Token 时发生异常: ({type(e)}) {e}")
        return 1


def read_token_from(
    source: Literal["keyring", "komac", "env", "glm"] | str,
) -> str | None:
    """
    尝试从指定的源读取 GitHub Token。

    不会输出错误信息。

    Args:
        source: 指定的读取源。

    Returns:
        str: 读取到的 GitHub Token。
        None: 读取失败。

    Raises:
        ValueError: 未知的 GitHub Token 读取源。
        keyring.errors.KeyringError: `keyring.get_password()` 抛出的异常。
    """

    match source:
        case "env":
            return os.getenv("GITHUB_TOKEN")
        case "keyring":
            return keyring.get_password("DuckStudio.Sundry-GitHubToken", "GitHubToken")
        case "komac":
            return keyring.get_password(
                "github-access-token.komac", "github-access-token"
            )
        case "glm":
            return keyring.get_password(
                "github-access-token.glm", "github-access-token"
            )
        case _:
            raise ValueError(f"未知的 GitHub Token 读取源: {source}。")


def read_token(silent: bool = False) -> str | None:
    """
    尝试从配置文件中指定的源读取 GitHub Token。

    Args:
        silent: 是否保持沉默（不输出错误信息）。

    Returns:
        str: 读取到的 Token。
        None: 读取失败或配置不使用 GitHub Token。
    """

    try:
        source = 读取配置("github.token")

        if source is DO_NOT_USE:
            if not silent:
                print(f"{MSHead.Information} 配置要求不使用 GitHub Token。")
            return None

        if not isinstance(source, str):
            raise OperationFailed("未能从配置文件中获取 GitHub Token 读取源。")

        token = read_token_from(source)
        if not token:
            raise OperationFailed(
                f"未能从 {'环境变量 GITHUB_TOKEN' if source == 'env' else source} 读取 GitHub Token。"
            )

        return token
    except (OperationFailed, keyring.errors.KeyringError, ValueError) as e:
        if not silent:
            print(f"{MSHead.Error} 读取 GitHub Token 失败：{Fore.RED}{e}{Fore.RESET}")
        return None
