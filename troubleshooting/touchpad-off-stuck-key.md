# Touchpad Dead, TrackPoint Still Works: a Stuck Key

**Date:** 2026-12-22
**Seen On:** ThinkPad E14 Gen 7, `GXTP5440:00 27C6:0F91` (Goodix I2C), Fedora 45 Workstation (GNOME, Wayland), libinput 1.33.1

> **Note:** This is not specific to the Goodix touchpad. It can happen on any touchpad that libinput drives with *disable while typing* on, which is GNOME's default.

## Symptom

- The touchpad stops moving the cursor and stops clicking, typically after a resume from suspend.
- The TrackPoint, or an external mouse, keeps working.
- Toggling the touchpad off and on in GNOME Settings (or with `gsettings set org.gnome.desktop.peripherals.touchpad send-events`) does not help.
- The touchpad hardware is fine: its events still reach `/dev/input/eventN`.

## Cause

The kernel still believes a key is held down, because its key-release event was lost (here: around a suspend and resume). libinput's *disable while typing* turns the touchpad off while a key is pressed and keeps it off for as long as any key stays down. A key that is never released keeps the touchpad off indefinitely. The TrackPoint is not affected, because *disable while typing* applies to touchpads only.

Typing other keys does not clear it; only a release of the stuck key itself does.

## Fix

Press and release the stuck key once. If you don't know which one it is, find it with the check below, or press and release every key of the main block row by row.

On 2026-12-22 the stuck keys were `4` (keycode 5) and `U` (keycode 22). Pressing each once brought the touchpad back immediately.

## Check: Which Keys Does the Kernel Think Are Held?

[`scripts/held-keys.py`](../scripts/held-keys.py) reads the current key state of every input device (the `EVIOCGKEY` ioctl), without waiting for events:

```bash
python3 scripts/held-keys.py
```

Run it without touching the keyboard or the touchpad. Every device should then report `none`. A key listed on the keyboard device (here `AT Translated Set 2 keyboard`) is the stuck key:

```
/dev/input/event3 AT Translated Set 2 keyboard: KEY_4 (5), KEY_U (22)
```

A finger resting on the touchpad shows up as `BTN_TOOL_FINGER (325), BTN_TOUCH (330)` on the touchpad device, which is normal.

The logged-in user of a desktop session can usually read the devices. If the script prints `cannot open`, run it with `sudo`. Key names come from `/usr/include/linux/input-event-codes.h` (package `kernel-headers`); without it the script prints the numbers only.

## Other Ways Out

- Turning off *disable while typing* should also bring the touchpad back without finding the key (not tested here):
  ```bash
  gsettings set org.gnome.desktop.peripherals.touchpad disable-while-typing false
  # afterwards, once the key is released:
  gsettings reset org.gnome.desktop.peripherals.touchpad disable-while-typing
  ```
- Logging out and back in restarts the compositor and clears its key state, at the cost of the open windows.

## How It Was Found

1. `journalctl -k` showed the touchpad still sending reports (with `i2c_hid.dyndbg=+p`, every report is logged).
2. Reading `/dev/input/event6` for 20 seconds while moving a finger counted 4,863 events, so the kernel and evdev layers worked, and GNOME Shell held the device open.
3. `EVIOCGKEY` on the keyboard device returned keycodes 5 and 22 as held while no key was pressed.
