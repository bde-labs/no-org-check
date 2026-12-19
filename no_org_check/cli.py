import os
import sys

WEIGHTS = (3, 2, 7, 6, 5, 4, 3, 2)


def judge(raw: bytes) -> tuple:
    if len(raw) == 65:
        return 1, b"error too-large\n"
    if raw.endswith(b"\n"):
        raw = raw[:-1]
    if any(byte < 0x30 or byte > 0x39 for byte in raw):
        return 1, b"error bad-char\n"
    if len(raw) != 9:
        return 1, b"error bad-length\n"
    remainder = sum((byte - 0x30) * weight for byte, weight in zip(raw, WEIGHTS)) % 11
    if remainder == 1 or raw[8] - 0x30 != (0 if remainder == 0 else 11 - remainder):
        return 1, b"error bad-check\n"
    return 0, b"no-org " + raw + b"\n"


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) != 1 or (argv[0].startswith("-") and argv[0] not in ("-", "-h", "--help")):
        sys.stderr.write("usage: no-org-check <file>\n")
        return 2
    path = argv[0]
    if path in ("-h", "--help"):
        sys.stdout.write("no-org-check <file>\nCheck one saved nine-digit organisation number.\n")
        return 0
    try:
        if path == "-":
            raw = sys.stdin.buffer.read(65)
        else:
            if os.path.islink(path):
                sys.stdout.buffer.write(b"error symlink\n")
                return 1
            fd = os.open(path, os.O_RDONLY)
            try:
                raw = os.read(fd, 65)
            finally:
                os.close(fd)
    except OSError:
        sys.stdout.buffer.write(b"error unreadable\n")
        return 1
    code, output = judge(raw)
    sys.stdout.buffer.write(output)
    return code


if __name__ == "__main__":
    sys.exit(main())
