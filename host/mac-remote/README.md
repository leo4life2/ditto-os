# Ditto Remote for macOS

Native menu-bar helper for hold-to-dictate, double-tap Return and guarded light-shake-to-Undo. Helper 0.2.5 lowers the linear-acceleration peak threshold from 0.85 g to 0.40 g, retaining two reversals and the two-second cooldown.

Read the complete setup and current verified scope in [FLOW-REMOTE.md](../../FLOW-REMOTE.md).

Build from the firmware root with `../../venv/bin/python tools/build_mac_remote.py`. The installation target is `/Applications/Ditto Remote.app`, retaining `local.scout.remote`. Use `--stage-only` to build without replacing the running app. Helper 0.3.2 is installed at that path, with existing settings and permission identity retained. It is displayed as Ditto Remote; mutable captures belong in `~/Library/Application Support/Ditto Remote/`. The Python path in Info.plist uses this project's existing environment. No login service is installed; launch manually.

Assets: `Assets/AppIcon.png`, `Assets/AppIcon.icns`, `Assets/GENERATION.md`. The menu-bar silhouette lives in `Menu.swift` and is a template image. Artwork, compact native layout, stable bundle identity, staged rollback and verification follow the user's mac-helper-apps skill.

Normal launch uses the system appearance. Development-only `--qa-appearance light|dark --qa-output /absolute/directory` captures this app's own views when its native menu is opened (Cmd-Shift-M in the test window). It does not capture other applications or synthesize input. Actual menu capture evidence is under `test-results/usb-mic-0.11.0/menu-light/` and `menu-dark/`.

The user refreshed Accessibility for helper 0.2.5 by removing the stale entry and adding the updated app; native UI confirms it is ready. Future ad-hoc updates may require another refresh. Firmware 0.11.59 is installed with Bluetooth enabled and hardware-tested automatic recovery. No TCC reset or bypass is part of this project. Keyboard control restores its saved enabled/paused state when permission and fresh device input are available. Quit releases held keys and terminates only the USB bridge the helper itself started. Reconnect never replays uncertain keystrokes or commands.

## Bluetooth clock synchronization (0.11.57 / helper 0.3.1)

The helper now sends the Mac's current time and UTC offset over the encrypted
Bluetooth control characteristic. It synchronizes on connection, about once a
minute when idle, and after a Mac time/time-zone change. Audio leases and pending
gesture feedback take priority. Clock maintenance does not wake the device.
The last offset and RTC time are retained; further time-zone/DST changes require
a connected helper (the device does not carry a time-zone database).

The 16-byte clock message uses byte 0 = 3, byte 1 = 0, a nonzero little-endian
16-bit request sequence at 2, Unix milliseconds as a little-endian 64-bit value
at 4, and signed seconds east of UTC as little-endian 32-bit value at 12.
The existing input packet remains version 1: flag bit 5 advertises clock support,
bit 6 indicates a valid clock, and bytes 26–27 acknowledge the applied request.
Older firmware receives only the original control messages. RTC writes run on
the services task, outside the Bluetooth callback. Unchanged offsets do not
cause repeated NVS writes.

Validation: production Swift-to-C++ wire round trip; old packet compatibility;
malformed/boundary inputs; time-zone signs and fractional-hour offsets; retry,
reconnect, wrap, DST and clock jumps; clock application without waking sleep or
changing brightness; existing gesture and audio-buffer regressions. The clock feature originally staged as firmware 0.11.57/helper 0.3.1 is now deployed in firmware 0.11.59/helper 0.3.2. The October 30 hardware suite verified Bluetooth clock updates, reconnect and sleeping-state preservation; the connected clock matched Mac time within one second.

## Hold-to-talk without held modifiers (helper 0.3.2)

Installed at `/Applications/Ditto Remote.app`, with the existing bundle identity
`local.scout.remote`. Ditto still uses hold-to-talk and release-to-finish, but
the Mac helper now pulses Flow’s configured Control–Option–Space hands-free
shortcut on each edge. Each pulse explicitly balances modifier down/up events;
macOS retains modifiers if only flagged Space events are posted. No modifier
stays pressed while recording, and app/Spaces changes no longer end a session.
Very short holds wait out Flow’s half-second cancellation window before finishing.
The release destination is used for guarded Undo bookkeeping. Escape cancels
ownership; disconnect finishes; secure input and explicit pause/quit cancel.

Validation on October 30: automated gesture/routing, short-hold, duplicate-release,
app-switch, disconnect, and guarded Undo checks passed. Live Bluetooth tests
produced the spoken test transcript in Flow while app switching and the Mission
Control shortcut were exercised. Runtime key-state checks showed no held keys
during recording or after release. A physical four-finger gesture was not
mechanically exercised. The helper is left running normally, without QA controls.
The device now runs 0.11.59, including Bluetooth clock synchronization and automatic radio recovery. Evidence: `outputs/handsfree-update-status.json` in the task workspace.
