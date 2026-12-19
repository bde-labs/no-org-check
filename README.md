A saved Norwegian organisation number is nine digits whose last digit is fixed by eight published weights and modulus 11.

[![Checks](https://github.com/bde-labs/no-org-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/no-org-check/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen) ![MIT](https://img.shields.io/badge/license-MIT-green)

## Quickstart

```sh
uvx --from git+https://github.com/bde-labs/no-org-check no-org-check samples/clean.txt
pipx install git+https://github.com/bde-labs/no-org-check
python3 -B -m no_org_check samples/clean.txt
```

```text
no-org 123456785
```

The failing sample prints:

```text
error bad-check
```

## What it checks

The file holds one token. One trailing line feed is optional. The token is nine ASCII digits. The first eight use weights 3, 2, 7, 6, 5, 4, 3, and 2 from the left. The sum is divided by 11. Remainder 0 requires check digit 0. Remainder 1 is rejected. Any other remainder requires check digit 11 minus the remainder.

The published field 123456785 has products 3, 4, 21, 24, 25, 24, 21, and 16. The sum is 138. The remainder is 6, and the check digit is 5.

A space, a hyphen, a letter, or any other non-digit is rejected. The tool does not remove grouping characters.

## Scope and non-goals

The tool reads one saved file or standard input. It does not contact a register, resolve a name, or check an identity number. It does not accept a right-to-left weight switch.

## Contributing

Issues, fixtures, and pull requests are welcome. From this directory, run `bash check`. The tests use the Python standard library and need no network.
