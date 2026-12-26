import os
import sys


USAGE = "usage: tw-ban-check <path>\n"
HELP = (USAGE + "\n"
        "Read one saved 8-digit business administration number from a file.\n"
        "The digit-sum total must be divisible by 5.\n"
        "When the 7th digit is 7, count that cell as 1 or as 0.\n")


def resolve_args(args):
    if len(args) != 1:
        return "usage", None
    if args[0] in ("-h", "--help"):
        return "help", None
    if args[0].startswith("-") and args[0] != "-":
        return "usage", None
    return "path", args[0]


def read_limited(path, opener=None, reader=None):
    if opener is None:
        opener = os.open
    if reader is None:
        reader = os.read
    try:
        fd = opener(path, os.O_RDONLY)
        try:
            data = reader(fd, 65)
        finally:
            os.close(fd)
    except OSError:
        return None, "unreadable"
    if len(data) > 64:
        return None, "too-large"
    return data, None


def classify(data):
    if data.endswith(b"\n"):
        data = data[:-1]
    if any(byte < 48 or byte > 57 for byte in data):
        return "bad-char"
    if len(data) != 8:
        return "bad-length"
    cells = []
    for byte, weight in zip(data, (1, 2, 1, 2, 1, 2, 4, 1)):
        product = (byte - 48) * weight
        cells.append(product // 10 + product % 10)
    total = sum(cells)
    if data[6] == 55:
        rest = total - cells[6]
        valid = rest % 5 == 0 or (rest + 1) % 5 == 0
    else:
        valid = total % 5 == 0
    return None if valid else "bad-check"


def main():
    kind, path = resolve_args(sys.argv[1:])
    if kind == "help":
        sys.stdout.write(HELP)
        return
    if kind == "usage":
        sys.stderr.write(USAGE)
        raise SystemExit(2)
    data, error = read_limited(path)
    if error is None:
        error = classify(data)
    if error is not None:
        sys.stdout.write("error " + error + "\n")
        raise SystemExit(1)
    sys.stdout.write("tw-ban-check " + data.rstrip(b"\n").decode("ascii") + "\n")


if __name__ == "__main__":
    main()
