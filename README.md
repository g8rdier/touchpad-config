# Linux Touchpad Fixes

Collection of touchpad configuration fixes for various devices running Linux.

## Purpose

This repository documents working solutions for common touchpad issues on Linux systems. Each device-specific configuration includes detailed implementation steps, verification procedures, and rollback instructions.

## Devices

| Device ID | Tested Laptop | Touchpad Hardware | Distribution | Documentation |
|-----------|---------------|-------------------|--------------|---------------|
| `GXTP5440:00 27C6:0F91` | ThinkPad E14 Gen 7 | Goodix I2C Touchpad | Fedora 43 | [View Fix](devices/thinkpad-goodix-gxtp5440.md) |

### Find Your Device ID

```bash
# List all input devices (Wayland or X11; needs sudo)
sudo libinput list-devices

# X11 only
xinput list

# Or check dmesg for touchpad info
dmesg | grep -i touchpad
```

## Troubleshooting

Problems that are not tied to one device:

- [Touchpad dead, TrackPoint still works: a stuck key](troubleshooting/touchpad-off-stuck-key.md), with [`scripts/held-keys.py`](scripts/held-keys.py) to find the key

## Contributing

Feel free to contribute fixes for other devices. Please include:
- Device model and touchpad hardware
- Linux distribution and version
- Complete implementation steps
- Verification procedures
- Rollback instructions

## License

MIT License - See [LICENSE](LICENSE) file for details.

## Structure

```
.
├── README.md
├── LICENSE
├── devices/
│   └── thinkpad-goodix-gxtp5440.md
├── troubleshooting/
│   └── touchpad-off-stuck-key.md
└── scripts/
    └── held-keys.py
```
