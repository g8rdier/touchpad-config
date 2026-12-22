# Goodix Touchpad Fix - ThinkPad GXTP5440

**Date:** 2026-01-26
**Tested On:** ThinkPad E14 Gen 7
**Touchpad:** GXTP5440:00 27C6:0F91 (Goodix I2C)
**OS:** Fedora 43 Workstation (Wayland)

> **Note:** This fix applies to any laptop with the `GXTP5440:00 27C6:0F91` touchpad, not just this specific ThinkPad model.

## Problem

Buggy touchpad behavior - cursor jumps or gets stuck when selecting text.

## Applied Fixes

### 1. GNOME Touchpad Settings (Wayland)

```bash
# Set speed to maximum for fast cursor movement
gsettings set org.gnome.desktop.peripherals.touchpad speed 1.0

# Set acceleration profile to "adaptive" (faster for quick movements, precise for slow ones)
gsettings set org.gnome.desktop.peripherals.touchpad accel-profile 'adaptive'
```

**Immediately active** - No reboot required

**Note:** The speed range is `-1.0` (slowest) to `1.0` (fastest). If you prefer more consistent movement without acceleration, use `accel-profile 'flat'` instead.

### 2. Disable Runtime Power Management

File: `/etc/udev/rules.d/90-goodix-touchpad.rules`
```
ACTION=="add", SUBSYSTEM=="i2c", DRIVER=="i2c_hid_acpi", ATTR{name}=="GXTP5440:00", ATTR{power/control}="on"
```

Activate with:
```bash
sudo udevadm control --reload-rules
sudo udevadm trigger
```

**Purpose:** Prevents touchpad from entering power-saving mode (known issue with Goodix I2C touchpads)

### 3. Add Kernel Parameters

```bash
sudo grubby --update-kernel=ALL --args="i2c_hid.dyndbg=+p"
```

**Purpose:** Enables debug logging for i2c_hid driver (helps with timing issues)

> **Correction (2026-12-22):** This only turns on debug logging. It does not change the driver's timing or behaviour: every touch report is written to the kernel log (about 1.5 million lines in one boot of 3.5 days on Fedora 45). It is useful only while debugging; remove it with the rollback step below.

### 4. Increase Polling Rate

File: `/etc/modprobe.d/goodix.conf`
```
options i2c_hid poll_interval=2
```

Rebuild initramfs:
```bash
sudo dracut -f
```

**Purpose:** Higher polling rate = smoother cursor movement

> **Correction (2026-12-22):** This has no effect. `i2c_hid` has no `poll_interval` parameter (`modinfo -p i2c_hid` lists none), and the kernel ignores the line at boot:
> ```
> i2c_hid: unknown parameter 'poll_interval' ignored
> ```
> The touchpad is interrupt-driven over I2C, so there is no polling rate to raise. Remove the file with the rollback step below. Of the fixes on this page, the udev rule of fix 2 is the one that changes the driver's behaviour.

## Verification After Reboot

### Power Management Status:
```bash
cat /sys/bus/i2c/devices/i2c-GXTP5440:00/power/control
```
**Expected:** `on` (not `auto`)

### Kernel Parameters:
```bash
cat /proc/cmdline | grep i2c_hid
```
**Expected:** should contain `i2c_hid.dyndbg=+p`

### GNOME Settings:
```bash
gsettings list-recursively org.gnome.desktop.peripherals.touchpad
```
**Expected:**
- `speed 1.0`
- `accel-profile 'adaptive'`

## Rollback

### Reset GNOME Settings:
```bash
gsettings reset org.gnome.desktop.peripherals.touchpad speed
gsettings reset org.gnome.desktop.peripherals.touchpad accel-profile
```

### Remove udev Rule:
```bash
sudo rm /etc/udev/rules.d/90-goodix-touchpad.rules
sudo udevadm control --reload-rules
```

### Remove Kernel Parameters:
```bash
sudo grubby --update-kernel=ALL --remove-args="i2c_hid.dyndbg=+p"
```

### Remove Modprobe Config:
```bash
sudo rm /etc/modprobe.d/goodix.conf
sudo dracut -f
```

## References

- Ubuntu Bug #1811929: Fix not working Goodix touchpad
- Ubuntu Bug #1853842: Make Goodix I2C touchpads work
- Runtime PM on I2C HID causes many issues with minimal power savings

## Touchpad Dead After Resume, TrackPoint Works

Not a Goodix problem: see [Touchpad Dead, TrackPoint Still Works: a Stuck Key](../troubleshooting/touchpad-off-stuck-key.md).

## Alternative: TrackPoint

If touchpad continues to have issues:
- This laptop has a TrackPoint (TPPS/2 Elan TrackPoint)
- More precise for text selection
- No accidental touch input issues
