#!/usr/bin/env python3
"""List the keys and buttons the kernel currently believes are held down.

Reads every /dev/input/event* device with the EVIOCGKEY ioctl, which returns
the kernel's key state without waiting for an event. Needs read access to the
devices: the logged-in user on a desktop session usually has it; otherwise run
it with sudo.
"""
import fcntl
import glob
import os
import re

KEY_MAX_BYTES = 96  # KEY_MAX is 0x2ff, so 768 bits


def _ioc_read(nr: int, size: int) -> int:
    return (2 << 30) | (size << 16) | (ord("E") << 8) | nr


def _key_names() -> dict[int, str]:
    names: dict[int, str] = {}
    try:
        with open("/usr/include/linux/input-event-codes.h") as header:
            for line in header:
                match = re.match(r"#define\s+((?:KEY|BTN)_\w+)\s+(0x[0-9a-fA-F]+|\d+)\b", line)
                if match:
                    names.setdefault(int(match.group(2), 0), match.group(1))
    except OSError:
        pass  # kernel headers not installed: print numbers only
    return names


def main() -> None:
    names = _key_names()
    for path in sorted(glob.glob("/dev/input/event*"), key=lambda p: int(p.rsplit("event", 1)[1])):
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
        except OSError as error:
            print(f"{path}: cannot open ({error.strerror})")
            continue
        try:
            raw = fcntl.ioctl(fd, _ioc_read(0x06, 256), bytes(256))
            name = raw.split(b"\0", 1)[0].decode(errors="replace")
            bits = fcntl.ioctl(fd, _ioc_read(0x18, KEY_MAX_BYTES), bytes(KEY_MAX_BYTES))
        except OSError:
            continue  # device without keys
        finally:
            os.close(fd)
        held = [code for code in range(KEY_MAX_BYTES * 8) if bits[code // 8] >> (code % 8) & 1]
        if held:
            labels = ", ".join(f"{names.get(code, '?')} ({code})" for code in held)
            print(f"{path} {name}: {labels}")
        else:
            print(f"{path} {name}: none")


if __name__ == "__main__":
    main()
