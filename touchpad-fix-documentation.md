# Goodix Touchpad Fix - Dokumentation

Datum: 2026-01-26
Laptop: ThinkPad mit GXTP5440:00 27C6:0F91 Touchpad
OS: Fedora 43 Workstation (Wayland)

## Problem
Touchpad buggy - Cursor rutscht weg oder bleibt hängen beim Textmarkieren

## Durchgeführte Fixes

### 1. GNOME Touchpad-Einstellungen (Wayland)
```bash

# Geschwindigkeit reduziert für mehr Präzision
gsettings set org.gnome.desktop.peripherals.touchpad speed -0.15

# Beschleunigungsprofil auf "flat" (gleichmäßigere Bewegung)
gsettings set org.gnome.desktop.peripherals.touchpad accel-profile 'flat'
```

**Sofort aktiv** - Kein Neustart nötig

### 2. Runtime Power Management deaktiviert
Datei: `/etc/udev/rules.d/90-goodix-touchpad.rules`
```
ACTION=="add", SUBSYSTEM=="i2c", DRIVER=="i2c_hid_acpi", ATTR{name}=="GXTP5440:00", ATTR{power/control}="on"
```

Aktiviert mit:
```bash
sudo udevadm control --reload-rules
sudo udevadm trigger
```

**Zweck:** Verhindert, dass das Touchpad in Stromsparmodus geht (bekanntes Problem bei Goodix I2C Touchpads)

### 3. Kernel-Parameter hinzugefügt
```bash
sudo grubby --update-kernel=ALL --args="i2c_hid.dyndbg=+p"
```

**Zweck:** Aktiviert Debug-Logging für i2c_hid Treiber (hilft bei Timing-Problemen)

### 4. Polling-Rate erhöht
Datei: `/etc/modprobe.d/goodix.conf`
```
options i2c_hid poll_interval=2
```

Initramfs neu gebaut:
```bash
sudo dracut -f
```

**Zweck:** Höhere Polling-Rate = glattere Cursor-Bewegung

## Nach Neustart überprüfen

### Power Management Status:
```bash
cat /sys/bus/i2c/devices/i2c-GXTP5440:00/power/control
```
**Erwartet:** `on` (nicht `auto`)

### Kernel-Parameter:
```bash
cat /proc/cmdline | grep i2c_hid
```
**Erwartet:** sollte `i2c_hid.dyndbg=+p` enthalten

### GNOME Settings:
```bash
gsettings list-recursively org.gnome.desktop.peripherals.touchpad
```
**Erwartet:**
- `tap-and-drag false`
- `speed -0.15`
- `accel-profile 'flat'`

## Rückgängig machen

### GNOME Settings zurücksetzen:
```bash
gsettings reset org.gnome.desktop.peripherals.touchpad tap-and-drag
gsettings reset org.gnome.desktop.peripherals.touchpad speed
gsettings reset org.gnome.desktop.peripherals.touchpad accel-profile
```

### udev-Regel entfernen:
```bash
sudo rm /etc/udev/rules.d/90-goodix-touchpad.rules
sudo udevadm control --reload-rules
```

### Kernel-Parameter entfernen:
```bash
sudo grubby --update-kernel=ALL --remove-args="i2c_hid.dyndbg=+p"
```

### Modprobe-Config entfernen:
```bash
sudo rm /etc/modprobe.d/goodix.conf
sudo dracut -f
```

## Quellen
- Ubuntu Bug #1811929: Fix not working Goodix touchpad
- Ubuntu Bug #1853842: Make Goodix I2C touchpads work
- Runtime PM auf I2C HID verursacht viele Probleme bei wenig Stromersparnis

## Alternative: TrackPoint
Falls Touchpad weiterhin Probleme macht:
- Dein Laptop hat einen TrackPoint (TPPS/2 Elan TrackPoint)
- Präziser für Textauswahl
- Keine Probleme mit versehentlichen Touch-Eingaben
