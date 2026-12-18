import argparse
import os
import subprocess
import time
from pathlib import Path

from catfood.functions.files import open_file
from catfood.functions.format.github import ResolvesIssue
from catfood.functions.print import MSHead
from catfood.functions.terminal import runCommand
from colorama import Fore

from function.constant.general import RETRY_INTERVAL
from function.files.manifest import (
    FormatManifest,
    find_reviewers,
    validate_manifest,
    获取清单目录,
)
from function.git.format import branchName
from function.github.pr import submitPR
from function.interactions import ask_for_reviewers
from function.maintain.config import 读取配置
from tools import sync


def main(args: list[str]) -> int:
    """
    `sundry modify` 命令的入口函数。

    Args:
        args: `sundry modify <包标识符> <包版本> [解决的议题或修改信息]`

    Returns:
        int: 退出代码。
    """

    parser = argparse.ArgumentParser(
        prog="sundry modify",
        description="修改指定包版本的清单",
        allow_abbrev=False,
    )
    parser.add_argument("identifier", help="包标识符")
    parser.add_argument("version", help="包版本")
    parser.add_argument("information", nargs="?", help="解决的议题或修改信息")

    try:
        parsed_args = parser.parse_args(args)
    except SystemExit:
        return 1

    return modify_package_version(
        parsed_args.identifier,
        parsed_args.version,
        (ResolvesIssue(parsed_args.information) or parsed_args.information),
    )


def modify_package_version(identifier: str, version: str, information: str | None) -> int:
    """
    修改指定的包版本的清单。

    Args:
        identifier: 指定的包的标识符。
        version: 指定的包的版本。
        information: 解决的议题或修改信息。

    Returns:
        int: 退出代码。
    """

    print(f"{MSHead.Information} 准备修改 {Fore.BLUE}{identifier}{Fore.RESET} 版本 {Fore.BLUE}{version}{Fore.RESET} ...")

    winget_pkgs_dir = 读取配置("paths.winget-pkgs")
    if not isinstance(winget_pkgs_dir, str):
        return 1

    manifest_dir = 获取清单目录(identifier, version, winget_pkgs目录=winget_pkgs_dir)
    if manifest_dir:
        manifest_dir = Path(manifest_dir)
    else:
        print(f"{MSHead.Error} 获取清单目录失败")
        return 1

    print(f"{MSHead.Information} 同步上游仓库修改...")
    result = sync.main()
    if result:
        return result
    del result

    reviewers = find_reviewers(identifier, Path(winget_pkgs_dir))
    if reviewers:
        match ask_for_reviewers(reviewers, "修改"):
            case "cancel":
                return -1
            case "continue_with_mention":
                information = f"{f'{information}\n\n' if information else ''}{f'{" , ".join([f"@{reviewer}" for reviewer in reviewers])} PTAL' if reviewers else ''}"
            case "continue_without_mention":
                pass
    del reviewers

    new_branch = branchName(f"Modify-NS_{identifier}-{version}-{int(time.time())}")
    print(f"{MSHead.Information} 切换到新分支 {Fore.BLUE}{new_branch}{Fore.RESET} ...")
    try:
        subprocess.run(["git", "checkout", "-b", new_branch], cwd=winget_pkgs_dir, check=True)
    except subprocess.CalledProcessError as e:
        print(f"{MSHead.Error} 签出分支失败，Git 返回非零退出代码 {Fore.RED}{e.returncode}{Fore.RESET}")
        return e.returncode

    print(f"{MSHead.Information} 格式化并打开清单文件...")
    for manifest_file in manifest_dir.iterdir():
        if manifest_file.suffix != ".yaml":
            print(f"{MSHead.Warning} {Fore.BLUE}{manifest_file.relative_to(winget_pkgs_dir)}{Fore.RESET} 似乎不是清单文件（.yaml）")
            continue

        with open(manifest_file, "r", encoding="utf-8") as f:
            manifest_content = f.read()

        manifest_content = FormatManifest(manifest_content, "# Modified with Sundry modify NS mode.")

        with open(manifest_file, "w", encoding="utf-8") as f:
            f.write(manifest_content)
        del manifest_content

        open_file(str(manifest_file))

    input(f"{MSHead.Message} 已打开清单文件，修改完后按 Enter 键继续...")

    print(f"{MSHead.Information} 验证清单...")
    result = validate_manifest(manifest_dir)
    if result:
        print(f"{MSHead.Error} 清单验证出现错误（winget validate 退出代码 {result}），请检查您的清单")
        input(f"{MSHead.Hint} 更正清单正确后按 Enter 键继续...")
    else:
        print(f"{MSHead.Success} 清单验证成功")
    del result

    print(f"{MSHead.Information} 暂存修改到 Git...")
    try:
        subprocess.run(["git", "add", manifest_dir], cwd=winget_pkgs_dir, check=True)
    except subprocess.CalledProcessError as e:
        print(f"{MSHead.Error} 暂存清单目录失败，Git 返回非零退出代码 {Fore.RED}{e.returncode}{Fore.RESET}")
        return e.returncode

    print(f"{MSHead.Information} 提交修改...")
    try:
        subprocess.run(["git", "commit", "-m", f"Modify: {identifier} version {version}", ("-S" if 读取配置("git.signature") else "--no-gpg-sign")], cwd=winget_pkgs_dir, check=True)
    except subprocess.CalledProcessError as e:
        print(f"{MSHead.Error} 提交修改失败，Git 返回非零退出代码 {Fore.RED}{e.returncode}{Fore.RESET}")
        return e.returncode

    print(f"{MSHead.Information} 推送修改到远程仓库...")
    # TODO https://github.com/DuckDuckStudio/catfood/issues/57
    cwd = Path.cwd()
    os.chdir(winget_pkgs_dir)
    result = runCommand(["git", "push", "origin", new_branch], retry=RETRY_INTERVAL)
    if result:
        print(f"{MSHead.Error} 推送到远程失败，Git 返回非零退出代码 {Fore.RED}{result}{Fore.RESET}")
        return result
    del result
    os.chdir(cwd)
    print(f"{MSHead.Success} 成功将修改推送到远程")

    success = submitPR(new_branch, identifier, version, "Modify", information)
    if not success:
        return 1

    print(f"{MSHead.Information} 清理工作区...")
    try:
        subprocess.run(["git", "switch", "master"], cwd=winget_pkgs_dir, check=True)
        subprocess.run(["git", "branch", "-D", new_branch], cwd=winget_pkgs_dir, check=True)
        print(f"{MSHead.Success} 清理完毕")
        return 0
    except subprocess.CalledProcessError as e:
        print(f"{MSHead.Error} 清理工作区失败，{Fore.BLUE}{' '.join(e.cmd)}{Fore.RESET} 返回非零退出代码 {Fore.RED}{e.returncode}{Fore.RESET}。")
        return e.returncode
