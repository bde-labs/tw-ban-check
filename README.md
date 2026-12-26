Check one saved 8-digit Taiwan business administration number without calling a registry.

[![Checks](https://github.com/bde-labs/tw-ban-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/tw-ban-check/actions/workflows/checks.yml)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)
![Zero dependencies](https://img.shields.io/badge/dependencies-zero-green)
![MIT](https://img.shields.io/badge/license-MIT-green)

## Quickstart

```bash
uvx --from git+https://github.com/bde-labs/tw-ban-check tw-ban-check samples/clean.txt
```

```bash
pipx install git+https://github.com/bde-labs/tw-ban-check
tw-ban-check samples/clean.txt
```

```bash
python3 -B -m tw_ban_check samples/clean.txt
```

## Example

```bash
python3 -B -m tw_ban_check samples/clean.txt
```

```
tw-ban-check 04595252
```

`samples/fail.txt` prints `error bad-check` and exits 1.

## What it checks

The file holds eight ASCII digits. Each digit is multiplied by 1, 2, 1, 2, 1, 2, 4, and 1. Each product is split into its tens digit and its units digit, and those two digits are added once. The number passes when that total is divisible by 5.

When the 7th digit is 7, that cell is 10. Count it as 1 or as 0. The number passes if either total is divisible by 5. `04595252` totals 35, so it passes even though 35 is not divisible by 10. `10458574` passes only when the cell is counted as 1. `10458575` passes only when the cell is counted as 0.

## Scope and non-goals

The tool reads one saved file. It does not call a registry. It does not accept a national ID, a 9-digit tax serial, spaces, or hyphens. A total that is divisible by 10 still passes, because that total is also divisible by 5. Divisible by 10 is not required.

## Contributing

Issues, extra fixtures, and pull requests are welcome.
