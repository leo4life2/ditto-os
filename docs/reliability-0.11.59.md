# Bluetooth recovery — deployed firmware 0.11.59

Measured October 30, 2026 on the connected Waveshare ESP32-S3 Touch AMOLED 2.06. Installed Mac helper: 0.3.2 at `/Applications/Ditto Remote.app`, bundle ID `local.scout.remote`.

## Confirmed fault and repair

Before changing state, the real device reported firmware 0.11.56, uptime 15,125 seconds, power-on reset, Bluetooth unavailable and startup result 6: its persisted enabled preference was false. The old startup/crash guard called `persist(false)` on temporary failures. This disabled subsequent starts indefinitely, explaining why restarting only the Mac helper could not recover this captured state. This does not establish the cause of every historical disconnect.

0.11.59 no longer changes that preference on a fault. Explicit start enables/persists it. Startup attempts use a retained 30/60/120-second backoff; a healthy interval clears the failure budget. Intentional reboots do not consume it. After four genuinely interrupted/failed attempts the guard retains USB access and stops automatic starts until cold power-on or explicit start, avoiding a rapid crash loop. A cold start resets the budget. Low-memory and USB-recording preflight conditions defer startup without disabling the user's preference.

Advertising setup/start return codes are checked; disconnected discovery is retried on the NimBLE host task every two seconds. Host resets clear stale connection/subscription/audio lease state. Diagnostics expose recovery state, advertising errors, disconnect reasons and last successful notifications. The explicit USB-only fault-injection action rejects use during microphone activity. Bluetooth encryption/bonding, renderer, physics and microphone DSP are unchanged.

The working data cable exposed the real runtime USB interface. The prior cable did not provide a usable update/diagnostic connection; changing software cannot make a charge-only cable carry data. Routine tested Bluetooth recovery now does not depend on that cable.

Raw local test artifacts referenced below are retained with the deployed private engineering checkpoint; this public document contains the aggregate findings.

## Hardware recovery qualification

`recovery.json` records **27 passing cases** over approximately 400 seconds:

| Workload | Measured result |
| --- | --- |
| Ten forced GAP disconnects | Automatic encrypted reconnect in 0.937–5.271 s |
| Three runs with two injected advertising failures each | Automatic recovery in 3.442–5.057 s |
| Three intentional quick reboots | Automatic encrypted reconnect in 3.423–6.181 s; no false startup-crash quarantine |
| Two consecutive interrupted-start simulations | Real retained guard and delayed start recovered in 40.212 / 65.890 s including reboot, USB recovery and Mac connection |
| Healthy interval | Startup guard and retained failure budget cleared automatically |
| Three forced sleep/wake cycles | Sleep brightness 10%; Bluetooth discovery recovered during sleep without waking the display |
| Three-minute connected soak | 89 samples remained connected and encrypted, no new checked hardware display/audio errors |
| Clock maintenance | Bluetooth clock updates received; final clock within one second of Mac |
| Awake animation sample | 29.82 presented FPS |

No manual `bluetooth.start` was used during these recovery cases. The first two startup backoff stages were exercised on hardware without deliberately crashing the CPU. Native tests cover the 120-second stage, exhausted guard, cold recovery and 10,000 repeated policy cycles. An actual watchdog/allocator crash and mechanical cable unplug were not induced. USB remained attached for diagnostics, so the clock check proves Bluetooth updates were applied, not exclusive transport isolation. The normal helper had previously been verified to use wireless dictation through BlackHole.

## Wireless microphone and performance

Both isolated 90-second microphone probes used the same installed signed helper binary over the encrypted BLE audio service. They never sent OS keyboard events or invoked cloud transcription. Temporary raw microphone PCM was deleted after analysis; only aggregate signal statistics are retained.

| Metric | Normal polling | Aggressive motion + polling stress |
| --- | --- | --- |
| Audio packets received | 4,440 | 4,442 |
| Lost packets / input buffer overflows | 0 / 0 | 0 / 0 |
| Output re-priming underflows | 2 | 3 |
| Audio notification gap p95 / max | 31.3 / 61.3 ms | 31.6 / 87.8 ms |
| Clipped PCM samples | 0 | 0 |
| Presented animation FPS | 27.65 | 25.61 |

The normal run used the helper's 40 ms USB polling interval without injected motion; the stress run used a 20 ms delay and 20 seconds of synthetic moving-avatar load. Hardware audio RX/TX and display error counters did not increase. The Mac output underflows above are re-priming events, so zero packet loss does **not** mean a proven uninterrupted acoustic output. No new human transcription quality or end-to-end speech latency claim is made.

**Both audio integrity checks passed, but both fixtures failed the >28 FPS gate.** The unmodified renderer is therefore not qualified for sustained 30 FPS under wireless dictation. The failed assertion logs are retained; this checkpoint fixes connection recovery without claiming a renderer performance improvement. Audio startup measurements (~1.2 s) include discovering/connecting a fresh isolated probe and are not warm hold-to-speech latency.

## Software and deployment checks

- `wireless_checks.py`: production audio buffer, microphone ADPCM/mute/leases, journal/archive, BLE wire format, recovery policy and advertising fault-injection tests passed.
- `clock_sync_check.py`: Swift-to-C++ clock wire format, bounds/time-zone handling and sleep-preserving application passed.
- Production advertising extracted under a native fault fixture: all setup/start failure stages plus 1,000 recovery cycles passed.
- Flash/readback hash verified. Firmware SHA-256: `666c7b75126488cc2b33cefd77f29cbc9858a538b4fc438afea2a8e0b9adae05`.
- The normal helper was restored. Its native test window showed USB connected, Bluetooth connected, keyboard permission ready, control enabled and BlackHole wireless microphone ready. The final device framebuffer was visually inspected: correct clock/date, existing character and charging/status layout.
- `final-state.json`, `final-display.png`, build identity and flash log retain the deployed evidence. Source provenance was checked against the sealed firmware before packaging.

This is a bounded recovery qualification. Multi-day reliability, an electrical current measurement and a full battery discharge cycle are not established here. The OpenAI voice/conversation service remains deferred.
