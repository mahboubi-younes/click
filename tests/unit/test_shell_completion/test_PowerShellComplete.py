import pytest

from click.core import Command
from click.shell_completion import CompletionItem
from click.shell_completion import PowerShellComplete
from click.shell_completion import _split_arg_string_powershell


def test_powershell_format_completion_escapes_help():
    pc = PowerShellComplete(Command("x"), {}, "x", "_X_COMPLETE")
    # Newlines (LF and CRLF) collapse to spaces so the help text stays
    # on a single line and doesn't break the 3-lines-per-item framing
    # consumed by the PowerShell completion script.
    item = CompletionItem("--at", help="first\nsecond\r\nthird")
    assert pc.format_completion(item) == "plain\n--at\nfirst second  third"
    # Items without help text use the "_" sentinel, matching the format
    # produced by ZshComplete.
    item = CompletionItem("--at")
    assert pc.format_completion(item) == "plain\n--at\n_"


@pytest.mark.parametrize(
    ("value", "expect"),
    [
        (r"mycli sub C:\Users\ann\doc", ["mycli", "sub", r"C:\Users\ann\doc"]),
        (r"mycli sub C:\Temp\\", ["mycli", "sub", r"C:\Temp\\"]),
        ("mycli 'folder with spaces' 'it''s fine'", ["mycli", "folder with spaces", "it's fine"]),
        ('mycli "folder with spaces"', ["mycli", "folder with spaces"]),
        ("mycli one` two", ["mycli", "one two"]),
        ("mycli ''", ["mycli", ""]),
        ('mycli ""', ["mycli", ""]),
        ("mycli '' next", ["mycli", "", "next"]),
        ('mycli "one`"two"', ["mycli", 'one"two']),
    ],
)
def test_split_arg_string_powershell(value, expect):
    assert _split_arg_string_powershell(value) == expect


def test_powershell_source_quotes_program_name():
    pc = PowerShellComplete(Command("x"), {}, "my cli's.exe", "_X_COMPLETE")
    source = pc.source()
    assert "-CommandName 'my cli''s.exe'" in source
    assert "& 'my cli''s.exe' 2>$null" in source


def test_powershell_get_completion_args_preserves_windows_path(monkeypatch):
    monkeypatch.setenv("COMP_WORDS", r"mycli sub C:\Users\ann\doc")
    monkeypatch.setenv("COMP_CWORD", "2")
    pc = PowerShellComplete(Command("x"), {}, "mycli", "_X_COMPLETE")
    assert pc.get_completion_args() == (["sub"], r"C:\Users\ann\doc")
