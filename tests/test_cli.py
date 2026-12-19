import hashlib
import io
import os
from pathlib import Path
import stat
import subprocess
import unittest
from types import SimpleNamespace
from unittest import mock

from no_org_check.cli import WEIGHTS, judge, main

ROOT = Path(__file__).resolve().parent.parent
USAGE = b"usage: no-org-check <file>\n"
HELP = b"no-org-check <file>\nCheck one saved nine-digit organisation number.\n"


class TestCli(unittest.TestCase):
    def run_cli(self, *args, module="no_org_check", input_bytes=b""):
        return subprocess.run(["python3", "-B", "-m", module, *args], cwd=ROOT,
                              input=input_bytes, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def assert_process(self, result, code, stdout, stderr=b""):
        self.assertEqual((result.returncode, result.stdout, result.stderr), (code, stdout, stderr))

    def test_diagram_products(self):
        self.assertEqual(WEIGHTS, (3, 2, 7, 6, 5, 4, 3, 2))
        products = [(byte - 0x30) * weight for byte, weight in zip(b"12345678", WEIGHTS)]
        self.assertEqual(products, [3, 4, 21, 24, 25, 24, 21, 16])
        self.assertEqual(sum(products), 138)

    def test_diagram_pass(self):
        raw = b"123456785\n"
        self.assertEqual(judge(raw), (0, b"no-org " + raw.rstrip(b"\n") + b"\n"))

    def test_diagram_pass_without_lf(self):
        raw = b"123456785"
        self.assertEqual(judge(raw), (0, b"no-org " + raw.rstrip(b"\n") + b"\n"))

    def test_diagram_bad_check(self):
        raw = b"123456786\n"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_remainder_zero_pass(self):
        raw = b"000000000"
        self.assertEqual(judge(raw), (0, b"no-org " + raw.rstrip(b"\n") + b"\n"))

    def test_remainder_zero_bad_check(self):
        raw = b"000000001"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_remainder_one_goal_zero(self):
        raw = b"123446780"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_remainder_one_goal_five(self):
        raw = b"123446785"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_right_to_left_remainder_one(self):
        raw = b"060000004"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_remainder_two_pass(self):
        raw = b"010000009"
        self.assertEqual(judge(raw), (0, b"no-org " + raw.rstrip(b"\n") + b"\n"))

    def test_remainder_two_bad_check(self):
        raw = b"010000000"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_remainder_three_pass(self):
        raw = b"070000008"
        self.assertEqual(judge(raw), (0, b"no-org " + raw.rstrip(b"\n") + b"\n"))

    def test_remainder_three_bad_check(self):
        raw = b"070000009"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_remainder_four_pass(self):
        raw = b"020000007"
        self.assertEqual(judge(raw), (0, b"no-org " + raw.rstrip(b"\n") + b"\n"))

    def test_remainder_four_bad_check(self):
        raw = b"020000008"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_remainder_five_pass(self):
        raw = b"080000006"
        self.assertEqual(judge(raw), (0, b"no-org " + raw.rstrip(b"\n") + b"\n"))

    def test_remainder_five_bad_check(self):
        raw = b"080000007"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_remainder_six_pass(self):
        raw = b"030000005"
        self.assertEqual(judge(raw), (0, b"no-org " + raw.rstrip(b"\n") + b"\n"))

    def test_remainder_six_bad_check(self):
        raw = b"030000006"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_remainder_seven_pass(self):
        raw = b"090000004"
        self.assertEqual(judge(raw), (0, b"no-org " + raw.rstrip(b"\n") + b"\n"))

    def test_remainder_seven_bad_check(self):
        raw = b"090000005"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_remainder_eight_pass(self):
        raw = b"040000003"
        self.assertEqual(judge(raw), (0, b"no-org " + raw.rstrip(b"\n") + b"\n"))

    def test_remainder_eight_bad_check(self):
        raw = b"040000004"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_remainder_nine_pass(self):
        raw = b"130000002"
        self.assertEqual(judge(raw), (0, b"no-org " + raw.rstrip(b"\n") + b"\n"))

    def test_remainder_nine_bad_check(self):
        raw = b"130000003"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_remainder_ten_pass(self):
        raw = b"050000001"
        self.assertEqual(judge(raw), (0, b"no-org " + raw.rstrip(b"\n") + b"\n"))

    def test_remainder_ten_bad_check(self):
        raw = b"050000002"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_all_nines_pass(self):
        raw = b"999999999"
        self.assertEqual(judge(raw), (0, b"no-org " + raw.rstrip(b"\n") + b"\n"))

    def test_all_nines_bad_check(self):
        raw = b"999999990"
        self.assertEqual(judge(raw), (1, b"error bad-check\n"))

    def test_empty_bad_length(self):
        raw = b""
        self.assertEqual(judge(raw), (1, b"error bad-length\n"))

    def test_lone_lf_bad_length(self):
        raw = b"\n"
        self.assertEqual(judge(raw), (1, b"error bad-length\n"))

    def test_eight_digits_bad_length(self):
        raw = b"12345678\n"
        self.assertEqual(judge(raw), (1, b"error bad-length\n"))

    def test_ten_digits_bad_length(self):
        raw = b"1234567850\n"
        self.assertEqual(judge(raw), (1, b"error bad-length\n"))

    def test_sixty_four_digits_bad_length(self):
        raw = b"1" * 64
        self.assertEqual(judge(raw), (1, b"error bad-length\n"))

    def test_sixty_four_digits_plus_lf_too_large(self):
        raw = b"1" * 64 + b"\n"
        self.assertEqual(judge(raw), (1, b"error too-large\n"))

    def test_sixty_five_digits_too_large(self):
        raw = b"1" * 65
        self.assertEqual(judge(raw), (1, b"error too-large\n"))

    def test_sixty_five_spaces_too_large(self):
        raw = b" " * 65
        self.assertEqual(judge(raw), (1, b"error too-large\n"))

    def test_space_bad_char(self):
        raw = b"1234 6785\n"
        self.assertEqual(judge(raw), (1, b"error bad-char\n"))

    def test_hyphen_bad_char(self):
        raw = b"12345678-\n"
        self.assertEqual(judge(raw), (1, b"error bad-char\n"))

    def test_letter_bad_char(self):
        raw = b"12345678A\n"
        self.assertEqual(judge(raw), (1, b"error bad-char\n"))

    def test_mva_suffix_bad_char(self):
        raw = b"123456785MVA\n"
        self.assertEqual(judge(raw), (1, b"error bad-char\n"))

    def test_grouped_spaces_bad_char(self):
        raw = b"123 456 785\n"
        self.assertEqual(judge(raw), (1, b"error bad-char\n"))

    def test_second_lf_bad_char(self):
        raw = b"123456785\n\n"
        self.assertEqual(judge(raw), (1, b"error bad-char\n"))

    def test_crlf_bad_char(self):
        raw = b"123456785\r\n"
        self.assertEqual(judge(raw), (1, b"error bad-char\n"))

    def test_bare_cr_bad_char(self):
        raw = b"123456785\r"
        self.assertEqual(judge(raw), (1, b"error bad-char\n"))

    def test_fullwidth_digit_bad_char(self):
        raw = "\uFF1123456785".encode("utf-8")
        self.assertEqual(judge(raw), (1, b"error bad-char\n"))

    def test_short_with_space_bad_char(self):
        raw = b"1234 678\n"
        self.assertEqual(judge(raw), (1, b"error bad-char\n"))

    def test_nul_bad_char(self):
        raw = b"123456785\x00"
        self.assertEqual(judge(raw), (1, b"error bad-char\n"))

    def test_no_args_usage(self):
        self.assert_process(self.run_cli(), 2, b"", USAGE)

    def test_two_paths_usage(self):
        with mock.patch("no_org_check.cli.os.open", side_effect=AssertionError("opened")):
            with mock.patch("sys.stderr", new_callable=io.StringIO) as err:
                self.assertEqual(main(["samples/clean.txt", "samples/failing.txt"]), 2)
                self.assertEqual(err.getvalue().encode(), USAGE)
        self.assert_process(self.run_cli("samples/clean.txt", "samples/failing.txt"), 2, b"", USAGE)

    def test_unknown_flag_usage(self):
        self.assert_process(self.run_cli("--nope"), 2, b"", USAGE)

    def test_double_dash_usage(self):
        self.assert_process(self.run_cli("--"), 2, b"", USAGE)

    def test_short_unknown_usage(self):
        self.assert_process(self.run_cli("-n"), 2, b"", USAGE)

    def test_newline_in_flag_usage(self):
        self.assert_process(self.run_cli("-\n"), 2, b"", USAGE)

    def test_help_short(self):
        self.assert_process(self.run_cli("-h"), 0, HELP)

    def test_help_long(self):
        self.assert_process(self.run_cli("--help"), 0, HELP)

    def test_help_with_path_is_usage(self):
        self.assert_process(self.run_cli("-h", "samples/clean.txt"), 2, b"", USAGE)

    def test_dash_stdin_clean(self):
        self.assert_process(self.run_cli("-", input_bytes=b"123456785\n"), 0, b"no-org 123456785\n")

    def test_module_main_usage(self):
        self.assert_process(self.run_cli(module="no_org_check"), 2, b"", USAGE)

    def test_module_cli_usage(self):
        self.assert_process(self.run_cli(module="no_org_check.cli"), 2, b"", USAGE)

    def test_clean_sample_stdout(self):
        result = self.run_cli("samples/clean.txt")
        self.assert_process(result, 0, b"no-org 123456785\n")
        self.assertEqual(hashlib.md5(result.stdout).hexdigest(), "4d5aff5ec48e19ca9fc1e8358276a518")

    def test_failing_sample_stdout(self):
        result = self.run_cli("samples/failing.txt")
        self.assert_process(result, 1, b"error bad-check\n")
        self.assertEqual(hashlib.md5(result.stdout).hexdigest(), "de7b50bd37fe82697068743acd95f631")

    def test_missing_path_unreadable(self):
        self.assert_process(self.run_cli("samples/missing.txt"), 1, b"error unreadable\n")

    def test_directory_unreadable(self):
        self.assert_process(self.run_cli("tests"), 1, b"error unreadable\n")

    def test_dot_git_path_unreadable(self):
        self.assert_process(self.run_cli(".git"), 1, b"error unreadable\n")

    def test_symlink_does_not_open(self):
        output = io.BytesIO()
        with mock.patch("no_org_check.cli.os.lstat", return_value=SimpleNamespace(st_mode=stat.S_IFLNK)), \
             mock.patch("no_org_check.cli.os.open", side_effect=AssertionError("opened")), \
             mock.patch("sys.stdout", new=SimpleNamespace(buffer=output)):
            self.assertEqual(main(["link"]), 1)
        self.assertEqual(output.getvalue(), b"error symlink\n")

    def test_open_oserror_unreadable(self):
        output = io.BytesIO()
        with mock.patch("no_org_check.cli.os.lstat", return_value=SimpleNamespace(st_mode=stat.S_IFREG)), \
             mock.patch("no_org_check.cli.os.open", side_effect=PermissionError), \
             mock.patch("sys.stdout", new=SimpleNamespace(buffer=output)):
            self.assertEqual(main(["file"]), 1)
        self.assertEqual(output.getvalue(), b"error unreadable\n")

    def test_read_oserror_unreadable(self):
        output = io.BytesIO()
        with mock.patch("no_org_check.cli.os.lstat", return_value=SimpleNamespace(st_mode=stat.S_IFREG)), \
             mock.patch("no_org_check.cli.os.open", return_value=42), \
             mock.patch("no_org_check.cli.os.read", side_effect=IsADirectoryError), \
             mock.patch("no_org_check.cli.os.close") as close, \
             mock.patch("sys.stdout", new=SimpleNamespace(buffer=output)):
            self.assertEqual(main(["file"]), 1)
            close.assert_called_once_with(42)
        self.assertEqual(output.getvalue(), b"error unreadable\n")

    def test_regular_gitdir_file_is_bad_char(self):
        output = io.BytesIO()
        with mock.patch("no_org_check.cli.os.lstat", return_value=SimpleNamespace(st_mode=stat.S_IFREG)), \
             mock.patch("no_org_check.cli.os.open", return_value=42), \
             mock.patch("no_org_check.cli.os.read", return_value=b"gitdir: unused\n") as read, \
             mock.patch("no_org_check.cli.os.close"), \
             mock.patch("sys.stdout", new=SimpleNamespace(buffer=output)):
            self.assertEqual(main(["file"]), 1)
            read.assert_called_once_with(42, 65)
        self.assertEqual(output.getvalue(), b"error bad-char\n")

    def test_check_script_is_offline(self):
        path = ROOT / "check"
        self.assertTrue(os.access(path, os.X_OK))
        contents = path.read_text()
        self.assertIn("python3 -B", contents)
        self.assertNotIn("mktemp", contents)

    def test_packaging_metadata(self):
        contents = (ROOT / "pyproject.toml").read_text()
        for entry in ('name = "no-org-check"', 'version = "0.1.0"',
                      'build-backend = "setuptools.build_meta"',
                      'description = "Check one saved Norwegian organisation number offline."',
                      'requires-python = ">=3.9"', 'license = "MIT"',
                      'no-org-check = "no_org_check.cli:main"',
                      'Homepage = "https://github.com/bde-labs/no-org-check"',
                      'Issues = "https://github.com/bde-labs/no-org-check/issues"',
                      '"setuptools>=77"', 'packages = ["no_org_check"]'):
            self.assertIn(entry, contents)
