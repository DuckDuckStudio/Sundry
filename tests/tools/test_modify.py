import subprocess
from pathlib import Path
from typing import Literal
from unittest.mock import Mock

import pytest

from tools import modify


class TestMain:
    """
    对 `tools.modify` 模块中的 `main` 函数的测试。
    """

    @pytest.mark.parametrize(
        "args",
        [
            [],
            ["Example.Package", "--unknown"],
        ],
    )
    def test_main_returns_1_for_invalid_arguments(
        self,
        args: list[str],
        capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """
        `main` 函数应在参数缺失或存在未知参数时返回 1。
        """

        fake_modify_package_version = Mock()
        monkeypatch.setattr(
            modify, "modify_package_version", fake_modify_package_version
        )

        assert modify.main(args) == 1
        assert capsys.readouterr().err
        fake_modify_package_version.assert_not_called()

    def test_main_passes_parsed_arguments_to_modify_package_version_function(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """
        `main` 函数应将解析后的参数传递给包版本修改函数。
        """

        fake_resolves_issue = Mock(return_value=None)
        fake_modify_package_version = Mock(return_value=0)
        monkeypatch.setattr(modify, "ResolvesIssue", fake_resolves_issue)
        monkeypatch.setattr(
            modify, "modify_package_version", fake_modify_package_version
        )

        result = modify.main(["Example.Package", "1.2.3", "Update metadata"])

        assert result == 0
        fake_resolves_issue.assert_called_once_with("Update metadata")
        fake_modify_package_version.assert_called_once_with(
            "Example.Package", "1.2.3", "Update metadata"
        )

    def test_main_passes_resolved_issue_information_to_modify_package_version_function(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """
        `main` 函数应优先将解析后的议题信息传递给包版本修改函数。
        """

        fake_resolves_issue = Mock(return_value="- Resolves #123")
        fake_modify_package_version = Mock(return_value=0)
        monkeypatch.setattr(modify, "ResolvesIssue", fake_resolves_issue)
        monkeypatch.setattr(
            modify, "modify_package_version", fake_modify_package_version
        )

        assert modify.main(["Example.Package", "1.2.3", "#123"]) == 0
        fake_modify_package_version.assert_called_once_with(
            "Example.Package", "1.2.3", "- Resolves #123"
        )


class TestModifyPackageVersion:
    """
    对 `tools.modify` 模块中的 `modify_package_version` 函数的测试。
    """

    type MockPaths = Literal[
        "winget_pkgs_dir", "manifest_dir", "manifest_file", "non_manifest_file"
    ]

    @pytest.fixture
    def mock_environment(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> tuple[dict[MockPaths, Path], dict[str, Mock]]:
        """
        创建隔离的清单目录并模拟外部依赖。

        Returns:
            tuple[dict[str, Path], dict[str, Mock]]:
                dict[MockPaths, Path]: Mock 路径字典。
                dict[str, Mock]: Mock 函数字典。
        """

        winget_pkgs_dir = tmp_path / "winget-pkgs"
        manifest_dir = winget_pkgs_dir / "manifests" / "e" / "Example" / "Package"
        manifest_dir.mkdir(parents=True)
        manifest_file = manifest_dir / "Example.Package.yaml"
        manifest_file.write_text(
            "version: 1.2.3\nurl: http://example.test\n", encoding="utf-8"
        )
        non_manifest_file = manifest_dir / "no-manifest-file.txt"
        non_manifest_file.write_text("not a manifest file", encoding="utf-8")

        def fake_read_config(config_item: str) -> str:
            assert config_item == "paths.winget-pkgs"
            return str(winget_pkgs_dir)

        from function.files.manifest import FormatManifest

        mocks: dict[str, Mock] = {
            "read_config": Mock(side_effect=fake_read_config),
            "get_manifest_directory": Mock(return_value=str(manifest_dir)),
            "sync": Mock(return_value=0),
            "find_reviewers": Mock(return_value=[]),
            "ask_for_reviewers": Mock(return_value="continue_without_mention"),
            "branch_name": Mock(return_value="Modify-NS_Example.Package-1.2.3-123"),
            "subprocess_run": Mock(),
            "format_manifest": Mock(side_effect=FormatManifest),
            "open_file": Mock(return_value=0),
            "input": Mock(return_value=""),
            "validate": Mock(return_value=0),
            "run_command": Mock(return_value=0),
            "submit_pr": Mock(return_value=True),
            "time": Mock(return_value=123.4),
        }
        monkeypatch.setattr(modify, "读取配置", mocks["read_config"])
        monkeypatch.setattr(modify, "获取清单目录", mocks["get_manifest_directory"])
        monkeypatch.setattr(modify.sync, "main", mocks["sync"])
        monkeypatch.setattr(modify, "find_reviewers", mocks["find_reviewers"])
        monkeypatch.setattr(modify, "ask_for_reviewers", mocks["ask_for_reviewers"])
        monkeypatch.setattr(modify, "branchName", mocks["branch_name"])
        monkeypatch.setattr(modify.subprocess, "run", mocks["subprocess_run"])
        monkeypatch.setattr(modify, "FormatManifest", mocks["format_manifest"])
        monkeypatch.setattr(modify, "open_file", mocks["open_file"])
        monkeypatch.setattr("builtins.input", mocks["input"])
        monkeypatch.setattr(modify, "validate_manifest", mocks["validate"])
        monkeypatch.setattr(modify, "runCommand", mocks["run_command"])
        monkeypatch.setattr(modify, "submitPR", mocks["submit_pr"])
        monkeypatch.setattr(modify.time, "time", mocks["time"])

        # fmt: off
        return {
            "winget_pkgs_dir": winget_pkgs_dir,
            "manifest_dir": manifest_dir,
            "manifest_file": manifest_file,
            "non_manifest_file": non_manifest_file
        }, mocks
        # fmt: on

    def test_modify_package_version_returns_error_for_no_repository_path(
        self, mock_environment: tuple[dict[MockPaths, Path], dict[str, Mock]]
    ) -> None:
        """
        `modify_package_version` 函数应在未能获取仓库路径时停止。
        """

        mocks = mock_environment[1]
        mocks["read_config"].side_effect = None
        mocks["read_config"].return_value = None

        assert modify.modify_package_version("Example.Package", "1.2.3", None) == 1
        mocks["get_manifest_directory"].assert_not_called()
        mocks["sync"].assert_not_called()

    def test_modify_package_version_returns_error_when_get_manifest_directory_failed(
        self,
        mock_environment: tuple[dict[MockPaths, Path], dict[str, Mock]],
    ) -> None:
        """
        `modify_package_version` 函数应在获取清单目录失败时停止。
        """

        mocks = mock_environment[1]
        mocks["get_manifest_directory"].return_value = None

        assert modify.modify_package_version("Example.Package", "1.2.3", None) == 1
        mocks["sync"].assert_called_once_with()

    def test_modify_package_version_returns_sync_failure(
        self,
        mock_environment: tuple[dict[MockPaths, Path], dict[str, Mock]],
    ) -> None:
        """
        `modify_package_version` 函数应在同步失败时返回同步错误代码。
        """

        mocks = mock_environment[1]
        mocks["sync"].return_value = 7

        assert modify.modify_package_version("Example.Package", "1.2.3", None) == 7
        mocks["find_reviewers"].assert_not_called()
        mocks["subprocess_run"].assert_not_called()

    def test_modify_package_version_stops_when_ask_for_reviewers_cancel(
        self,
        mock_environment: tuple[dict[MockPaths, Path], dict[str, Mock]],
    ) -> None:
        """
        `modify_package_version` 函数应在“询问是否提及审查者”时选择“取消”时停止后续操作。
        """

        mocks = mock_environment[1]
        mocks["find_reviewers"].return_value = ["reviewer"]
        mocks["ask_for_reviewers"].return_value = "cancel"

        assert modify.modify_package_version("Example.Package", "1.2.3", None) == 1
        mocks["subprocess_run"].assert_not_called()

    @pytest.mark.parametrize(
        ("validation_result", "expected_input_count"), [(0, 1), (3, 2)]
    )
    def test_modify_package_version_completes_the_manifest_workflow(
        self,
        mock_environment: tuple[dict[MockPaths, Path], dict[str, Mock]],
        capsys: pytest.CaptureFixture[str],
        validation_result: int,
        expected_input_count: int,
    ) -> None:
        """
        `modify_package_version` 函数应格式化、验证并提交清单修改。
        """

        mocks = mock_environment[1]
        mocks["read_config"].side_effect = [
            str(mock_environment[0]["winget_pkgs_dir"]),
            None,
        ]
        mocks["find_reviewers"].return_value = ["reviewer1", "reviewer2"]
        mocks["ask_for_reviewers"].return_value = "continue_with_mention"
        mocks["validate"].return_value = validation_result

        information = "更新信息"
        result = modify.modify_package_version("Example.Package", "1.2.3", information)

        assert result == 0
        mocks["format_manifest"].assert_called_once_with(
            """version: 1.2.3
url: http://example.test
""",
            "# Modified with Sundry modify NS mode.",
        )
        assert (
            mock_environment[0]["manifest_file"].read_text(encoding="utf-8")
            == """# Modified with Sundry modify NS mode.
# yaml-language-server: $schema=https://aka.ms/winget-manifest.version.1.28.0.schema.json

version: 1.2.3
url: http://example.test
"""
        )
        assert (
            mock_environment[0]["non_manifest_file"].read_text(encoding="utf-8")
            == "not a manifest file"
        )
        mocks["open_file"].assert_called_once_with(
            str(mock_environment[0]["manifest_file"])
        )
        assert mocks["input"].call_count == expected_input_count
        mocks["validate"].assert_called_once_with(mock_environment[0]["manifest_dir"])
        mocks["subprocess_run"].assert_any_call(
            ["git", "checkout", "-b", "Modify-NS_Example.Package-1.2.3-123"],
            cwd=mock_environment[0]["winget_pkgs_dir"],
            check=True,
        )
        mocks["subprocess_run"].assert_any_call(
            ["git", "commit", "-m", "Modify: Example.Package version 1.2.3"],
            cwd=mock_environment[0]["winget_pkgs_dir"],
            check=True,
        )
        mocks["run_command"].assert_called_once_with(
            ["git", "push", "origin", "Modify-NS_Example.Package-1.2.3-123"],
            retry=modify.RETRY_INTERVAL,
            cwd=mock_environment[0]["winget_pkgs_dir"],
        )
        mocks["submit_pr"].assert_called_once_with(
            "Modify-NS_Example.Package-1.2.3-123",
            "Example.Package",
            "1.2.3",
            "Modify",
            f"{information}\n\n@reviewer1 , @reviewer2 PTAL",
        )
        output = capsys.readouterr().out
        if validation_result:
            assert "清单验证出现错误" in output

    def test_modify_package_version_returns_checkout_error_code(
        self,
        mock_environment: tuple[dict[MockPaths, Path], dict[str, Mock]],
    ) -> None:
        """
        `modify_package_version` 函数应在创建分支失败时返回 Git 错误代码。
        """

        mocks = mock_environment[1]
        mocks["subprocess_run"].side_effect = subprocess.CalledProcessError(
            9, ["git", "checkout"]
        )

        assert modify.modify_package_version("Example.Package", "1.2.3", None) == 9
        mocks["subprocess_run"].assert_called_once_with(
            ["git", "checkout", "-b", "Modify-NS_Example.Package-1.2.3-123"],
            cwd=mock_environment[0]["winget_pkgs_dir"],
            check=True,
        )
        mocks["validate"].assert_not_called()
