import contextlib
import io
import os
import subprocess
import sys
import unittest

from tw_ban_check import cli


HELP = (b"usage: tw-ban-check <path>\n\n"
        b"Read one saved 8-digit business administration number from a file.\n"
        b"The digit-sum total must be divisible by 5.\n"
        b"When the 7th digit is 7, count that cell as 1 or as 0.\n")


class CommandTests(unittest.TestCase):
    def run_cli(self, *args, module="tw_ban_check", env=None):
        result = subprocess.run(
            [sys.executable, "-B", "-m", module, *args],
            input=b"", stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env,
        )
        return result.returncode, result.stdout, result.stderr

    def run_data(self, data, limited=False):
        original_args, original_read = sys.argv, cli.read_limited
        out, err = io.StringIO(), io.StringIO()
        try:
            sys.argv = ["tw-ban-check", "input"]
            if limited:
                cli.read_limited = lambda path: original_read(
                    path, lambda path, flags: os.open("samples/clean.txt", flags),
                    lambda fd, count: data,
                )
            else:
                cli.read_limited = lambda path: (data, None)
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    cli.main()
                    code = 0
                except SystemExit as exc:
                    code = exc.code
        finally:
            sys.argv, cli.read_limited = original_args, original_read
        return code, out.getvalue(), err.getvalue()

    def assert_data(self, data, verdict):
        if verdict is None:
            expected = (0, "tw-ban-check " + data.removesuffix(b"\n").decode("ascii") + "\n", "")
        else:
            expected = (1, "error " + verdict + "\n", "")
        self.assertEqual(self.run_data(data), expected)

    def test_help_short(self):
        self.assertEqual(self.run_cli("-h"), (0, HELP, b""))

    def test_help_long(self):
        self.assertEqual(self.run_cli("--help"), (0, HELP, b""))

    def test_help_same_at_two_columns(self):
        self.assertEqual(self.run_cli("--help", env={"COLUMNS": "20"}),
                         self.run_cli("--help", env={"COLUMNS": "200"}))

    def assert_usage(self, *args):
        self.assertEqual(self.run_cli(*args), (2, b"", b"usage: tw-ban-check <path>\n"))

    def test_usage_zero_args(self): self.assert_usage()
    def test_usage_two_args(self): self.assert_usage("a", "b")
    def test_usage_double_dash(self): self.assert_usage("--")
    def test_usage_help_me(self): self.assert_usage("--help-me")
    def test_usage_h_with_arg(self): self.assert_usage("-h", "file")
    def test_usage_hides_newline_argument(self): self.assert_usage("--bad\nargument")

    def test_dash_path_is_unreadable(self):
        self.assertEqual(self.run_cli("-"), (1, b"error unreadable\n", b""))

    def test_missing_path_unreadable(self):
        self.assertEqual(self.run_cli("missing-file"), (1, b"error unreadable\n", b""))

    def test_directory_unreadable(self):
        self.assertEqual(self.run_cli("samples"), (1, b"error unreadable\n", b""))

    def assert_limited(self, data, expected):
        calls = []
        def opener(path, flags):
            calls.append((path, flags))
            return os.open("samples/clean.txt", flags)
        def reader(fd, count):
            calls.append((fd, count))
            return data
        value, error = cli.read_limited("input", opener, reader)
        self.assertEqual(error, expected)
        self.assertEqual(value, None if expected else data)
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0], ("input", os.O_RDONLY))
        self.assertEqual(calls[1][1], 65)
        if error is None:
            self.assert_data(value, "bad-length")
        else:
            self.assertEqual(self.run_data(data, limited=True), (1, "error too-large\n", ""))

    def test_too_large_65_digits(self): self.assert_limited(b"1" * 65, "too-large")
    def test_too_large_65_letters(self): self.assert_limited(b"A" * 65, "too-large")
    def test_sixty_four_digits_bad_length(self): self.assert_limited(b"1" * 64, None)
    def test_sixty_four_digits_plus_lf_too_large(self): self.assert_limited(b"1" * 64 + b"\n", "too-large")

    def test_space_bad_char(self): self.assert_data(b"04595252 ", "bad-char")
    def test_hyphen_bad_char(self): self.assert_data(b"0459-5252", "bad-char")
    def test_letter_bad_char(self): self.assert_data(b"0459525A", "bad-char")
    def test_plus_bad_char(self): self.assert_data(b"+4595252", "bad-char")
    def test_nul_bad_char(self): self.assert_data(b"0459525\x00", "bad-char")
    def test_fullwidth_digit_bad_char(self): self.assert_data("０4595252".encode(), "bad-char")
    def test_letter_before_length(self): self.assert_data(b"1234567890A", "bad-char")
    def test_crlf_bad_char(self): self.assert_data(b"04595252\r\n", "bad-char")
    def test_two_lf_bad_char(self): self.assert_data(b"04595252\n\n", "bad-char")
    def test_empty_bad_length(self): self.assert_data(b"", "bad-length")
    def test_lone_lf_bad_length(self): self.assert_data(b"\n", "bad-length")
    def test_seven_digits_bad_length(self): self.assert_data(b"0459525", "bad-length")
    def test_nine_digits_bad_length(self): self.assert_data(b"045952520", "bad-length")
    def test_sixty_three_digits_plus_lf_bad_length(self): self.assert_data(b"1" * 63 + b"\n", "bad-length")
    def test_pass_04595257(self): self.assert_data(b"04595257", None)
    def test_pass_04595252_not_multiple_of_ten(self): self.assert_data(b"04595252", None)
    def test_fail_04595253(self): self.assert_data(b"04595253", "bad-check")
    def test_pass_10458575_only_zero(self): self.assert_data(b"10458575", None)
    def test_pass_10458574_only_one(self): self.assert_data(b"10458574", None)
    def test_pass_10458570_not_multiple_of_ten(self): self.assert_data(b"10458570", None)
    def test_fail_10458571_both(self): self.assert_data(b"10458571", "bad-check")
    def test_pass_00000000(self): self.assert_data(b"00000000", None)
    def test_fail_70000000_seven_not_seventh(self): self.assert_data(b"70000000", "bad-check")
    def test_pass_00000070(self): self.assert_data(b"00000070", None)
    def test_leading_zero_kept(self): self.assert_data(b"04595252", None)
    def test_one_trailing_lf(self): self.assert_data(b"04595252\n", None)

    def test_sample_clean(self):
        self.assertEqual(self.run_cli("samples/clean.txt"), (0, b"tw-ban-check 04595252\n", b""))

    def test_sample_fail(self):
        self.assertEqual(self.run_cli("samples/fail.txt"), (1, b"error bad-check\n", b""))

    def test_error_omits_input(self):
        for data, expected in ((b"04595252", None), (b"04595253", "bad-check"),
                               (b"0459525A", "bad-char"), (b"0459525", "bad-length")):
            self.assertEqual(cli.classify(data), expected)

    def test_pass_stderr_empty(self): self.assertEqual(self.run_cli("samples/clean.txt")[2], b"")
    def test_module_package(self): self.assertEqual(self.run_cli("samples/clean.txt"), (0, b"tw-ban-check 04595252\n", b""))
    def test_module_cli(self): self.assertEqual(self.run_cli("samples/fail.txt", module="tw_ban_check.cli"), (1, b"error bad-check\n", b""))
