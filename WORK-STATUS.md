# Current deployed state — October 30, 2026

**Firmware 0.11.59 / Mac helper 0.3.2** are installed. The helper lives at `/Applications/Ditto Remote.app`, retaining its identity and settings. BlackHole is installed and wireless microphone routing is working; the old installer-pending notes below are historical.

The recovery investigation captured the actual fault: firmware 0.11.56 was running normally with Bluetooth's saved enabled preference false (`startup_result=6`). Earlier startup/crash recovery wrote that preference off permanently. Version 0.11.59 separates the user's preference from temporary failures, retries advertising on the host task, and schedules bounded 30/60/120-second startup retries. Intentional reboots do not count as startup crashes. A healthy interval clears the retry budget. Repeated genuine startup crashes eventually stop retries until cold power-on or explicit retry, preserving USB recovery and avoiding a rapid crash loop.

All 27 hardware recovery cases passed, including 10 disconnects, three injected advertising failures, three intentional reboots, two delayed startup recoveries and three sleep/wake cycles. A three-minute connected soak stayed healthy. Bluetooth clock updates were received, the clock matched Mac time within one second, and radio recovery preserved the sleeping display. Native recovery, production advertising fault injection, clock, audio-buffer and journal regressions pass. See [full measurements and limitations](test-results/ble-robustness-0.11.59/RESULTS.md). This is bounded qualification, not a multi-day soak or battery-life measurement.

The helper's Control–Option–Space pulses are balanced on each dictation edge, so no modifiers stay down while talking. App changes no longer stop dictation. Live testing exercised an app switch and Mission Control shortcut; physical four-finger trackpad gestures were not mechanically exercised. Cloud AI conversation remains deferred. A full battery discharge cycle and electrical power measurement remain unfinished.

---

## Historical state — September 25, 2026

These notes describe the earlier release and pending work at that date; use the current deployed state above for operational decisions.

### Wireless microphone and battery diagnostics — September 25, 2026

Current flashed firmware: **0.11.56**. Mac helper **0.3.0** adds the Bluetooth microphone receiver and native Battery Report. The encrypted microphone stream, persistent minute logs, and automatic USB archival are implemented. The renderer, character artwork and physics are unchanged.

USB microphone regression fixed in 0.11.56: the normal helper/Bluetooth workload disrupted USB sample continuity despite zero FIFO errors. Moving the radio controller and host to core 0 isolates USB timing on core 1. Two native captures now match the prior clean baseline, with 46–48 ms mute tails. Gain and filtering are unchanged. Human dictation confirmation remains pending. See [USB results](test-results/usb-quality-0.11.55/RESULTS.md).

The Mac is unlocked. The separate official BlackHole installer is open at its license agreement; explicit approval is pending. It also declares an administrator-authenticated installation and required Mac restart. Flow still uses its existing Ditto USB input. **Actual wireless microphone routing into Flow and a physical cable-unplug gesture/speech test are not complete.** No battery discharge cycle or electrical current measurement has been made.

The reconnect investigation found insufficient persistent Bluetooth subscription slots: two slots for three subscriptions per peer. Firmware now reserves six slots for two bonds, with a compile-time guard. Protected subscriptions and serialized setup remove the redundant startup read. Fresh-connection and cold-reboot audio tests pass without the previous 30-second stall. See [wireless architecture](WIRELESS-AUDIO-AND-BATTERY.md) and [measured results](test-results/wireless-battery-0.11.51/RESULTS.md) for exact installation and validation state.

The sections below record older milestones; their pending items and version numbers are historical, not the current wireless status.

# Earlier engineering milestones (historical)

Updated September 25, 2026. **Firmware 0.11.50 and helper 0.2.9 are installed.** The helper update separates shortcut routing from optional Accessibility text inspection, addressing editors that do not expose a focused field. It also retains the test window after closing to prevent a verified reopen crash. Routing regression checks pass; final ChatGPT interaction is not verified because computer control prohibits access to that app. The updated helper's Accessibility grant is refreshed; the running app reports USB connected and keyboard control enabled. Closing and reopening the test window passes. See `test-results/chatgpt-focus-0.2.9/RESULTS.md`.

Bluetooth pairing remains unverified. The encrypted input/control path, reconnect/handoff logic, radio memory budget and recovery guard are implemented; radio startup and reboot persistence pass. Details remain in `test-results/bluetooth-0.11.45/RESULTS.md`.

## Bluetooth implementation and buffer correction — 0.11.50

The radio has approximately 17.5–17.9 KB of internal memory free after startup. Smaller native raster tiles preserve the artwork; a separate 18-row PSRAM compositor preserves 16-row sleep-clock patches. A captured assertion exposed that mismatch in earlier candidates; both its native reproducer and three on-device sleeping minute transitions pass after the fix. No character physics, shader, glow or behavior source changed.

Current USB Listening with the radio available measured **29.27 FPS**, with no added checked audio/display errors. This is not a connected Bluetooth workload measurement: macOS can see the BLE link, but encryption, notifications and control ACKs have not completed. The updated helper retains its Accessibility grant, installed path, visuals and preferences. Wireless microphone audio is not implemented; wireless controls use the Mac's microphone. Unlocking the Mac is required to inspect and finish pairing and end-to-end testing.

## Small green listening halo and plugged-in battery — 0.11.44

The green glow follows the upper body and fades away after listening; the lower body/background stays black. A small cached native-resolution stamp replaces six full-screen aurora backgrounds, recovering about 1.4 MiB of PSRAM. Unchanged glow positions require no extra redraw; movement includes both the previous and current footprints. The new rendering path matches its full analytic reference across all 16 clips, with no changes to the liquid physics, geometry or character lighting.

Active charging shows only an internal lightning bolt with the existing moving fill highlight. Full-on-external-power retains the same bolt without animation; discharging shows percentage. Charger decoding and PMIC settings are unchanged. The actual device reports full-on-USB (0x28/0x14), and its framebuffer was visually checked to show the bolt and no digits. Charging-animation and plug/unplug transitions were also checked with native fixtures; no physical discharge/charge cycle is claimed.

Measured USB Listening: **29.52 presented FPS** over 19.62 seconds, with zero added checked audio, USB, display, TE or scan faults. This is approximately 30 FPS, not a guaranteed ≥30 or substantial-headroom claim. Evidence, interaction checks, memory and source identity: `test-results/green-upper-glow-0.11.43/RESULTS.md` (directory retains the first candidate number).

## Full-screen listening glow and renderer optimization — 0.11.42

The old 96-pixel scene reservation is removed. The same framing is preserved through camera projection, while geometry, glow and touch projection use the full 410×502 background. The clock and status remain overlays. Actual normal and top-stretched framebuffer captures were inspected; there is no horizontal cutoff behind the clock. Sleep still settles, parks the body/audio and updates its lightweight overlays at 10% brightness.

The expensive moving aurora is replaced by a broad stationary mint/cyan/violet/pink light field with six cached intensity levels, built once at startup in PSRAM. The live character keeps its native resolution, lighting, geometry and liquid physics. Exact optimizations skip zero-weight bone work, cache unchanged clock strings and material lookups, and render/copy/transfer only affected regions, including the previous framebuffer's damage. UI/palette changes and captures fall back to complete drawing. Fullscreen TE synchronization remains enabled.

Measured with an actual USB microphone client: **29.61 presented FPS**, versus 20.18 for the initial aurora candidate. A short continuously moving held drag measured **29.21 FPS** with audio active. All checked audio/USB/display/TE/scan counters added zero in those final runs. This is approximately 30 FPS, not a guaranteed ≥30 FPS or large-headroom claim. Native optimized/reference rendering is pixel-identical across 3,360 frames covering all 16 clips; worker equivalence, display buffering, clock/layout, sleep/wake and physical-recovery emotes pass. Details, repeat measurement, source identity, rejected candidates and limitations: `test-results/listening-aurora-0.11.31/RESULTS.md`.

Wink receives weight 3 while each of the other six reactions receives weight 2, with no immediate repeat. The 10,000-pick fixture yielded 1,850 Winks. Helper packaging/Accessibility and all microphone processing are unchanged.

## Visible post-action emotes — 0.11.29

Confirmed remote-action reactions now own the authored skeleton and face after release, while the existing liquid integrator continues underneath. The face returns to physical control on clip expiry even if the device is still moving. Ordinary tap/hold recovery previously stayed non-quiet for almost four seconds, which consumed nearly the entire four-second emote. A new touch, recording, speech or sleep still takes priority; idle greetings retain their existing scheduling. Body physics, gestures, materials, status layout and helper are unchanged.

The original failure is reproduced: the old priority rule produces zero skeletal movement during the first three seconds after a held release. All seven reactions now pass after hold, double-tap and shake recovery (21 sanitizer-backed cases), with exact liquid-deformation identity. The unchanged ordinary Listening/pull/release sequence matches the previous build's 210-frame render hash exactly. Hardware tests exercise actual USB capture with injected held contact/release, double-tap edges, accepted feedback and live joint telemetry, plus native framebuffer inspection. These checks do not send Mac keys or claim a new human Wispr transcription test. Details, before/after movies and test limits: `test-results/emote-recovery-0.11.28/RESULTS.md`.

## Automatic reactions and status refinement — 0.11.27

Hello there plays after a random 25–45-second eligible quiet interval, without postponing sleep. Dictation release, Enter and accepted Undo randomly choose Yep, We did it, Heh, Pleased, Surprised, Wink or Thinking, avoiding immediate repeats. Touch, new dictation and sleep take priority. The helper acknowledges actual accepted actions and explicitly ends Listening despite macOS's USB transport tail. It now remembers enabled/paused control across updates; normal app reopening reveals the test window. Existing Accessibility permission is retained, and control is enabled.

Connection moves 18 pixels higher; battery moves 40 pixels lower. The white outline remains, with no outer black backing; charging replaces percentage with a filled internal lightning symbol. Other states, including full-on-USB, show percentage. The compact blue listening halo is three times brighter. The body/physics are unchanged.

Native layout/render checks and hardware audio/stretch/sleep/trigger checks pass. A real user dictation release was observed selecting Celebrate, but that check did not verify visible joint movement. The user subsequently exposed the recovery-priority bug fixed in 0.11.29. The final mixed mic/dictation interval averaged 25.69 FPS with zero added checked faults; it is not a sustained 30-FPS claim. A separate rapid-reaction stress run recorded eight scan-deadline misses, retained as a limitation in the report. Details and evidence: `test-results/status-spacing-0.11.27/RESULTS.md`.

## Centered status and charging clarity — 0.11.26

Connection is an icon above the clock; the battery is a narrow white-outlined bar at bottom-center. Green healthy fill and red at 20% or lower; a moving mint glint/bolt during actual charging; steady bolt when full on power; gray pause indicator for external power without charging; `--` for unavailable level. The PMIC poll now independently reads external power, presence, current direction and charger phase once per second. The physical board reports 0x28/0x14: 100%, external power, charge complete. The old active-charging-only boolean hid that full/plugged state. Charger settings are untouched.

Parked sleep updates the bottom battery patch and top connection separately. Native previews, 65,536 decoder cases, 4,562 sanitizer-backed layout/patch cases and final hardware recording/drag/mute/sleep/wake checks passed. Four actual captures match the production battery/connection pixels exactly. Two exact-pixel drawing refinements recovered the extra cost of placing the battery in the animated region: final short USB + Listening sample **26.82 FPS**, versus previous 26.95; no sustained 30-FPS claim. Zero added checked USB/audio/display/TE/scan faults in the final sample and interaction test. No physical charging cycle, Bluetooth pairing or new human Wispr transcription test is claimed. Source, references, screenshots and details: `test-results/status-centered-0.11.24/RESULTS.md`.

## Listening while stretched and compact status — 0.11.23

Actual USB microphone capture activates Listening even during a held stretch. The soft skeleton continues its head/hand pose under the unchanged liquid physics; a small blue halo follows the head. Device mute and sleep suppress the cue. Any app using Ditto USB can activate it. The cue follows the actual USB stream, so macOS can retain it briefly after an app closes; the native test client showed a four-second transport tail before the cue returned to Idle. This is separate from speech-onset latency.

The connection badge now shows only a USB/Bluetooth/offline icon. The battery narrows from 49 to 42 px, retaining the integrated percentage, proportional fill, green good-charge, gold warning, coral low-charge, and unknown state. Actual charging adds a pulsing bolt and three-second glint within the true filled amount. Small status bands update at 12 Hz during charging, including parked sleep.

Final microphone/Listening sample: **26.95 presented FPS**, versus **28.15** before these changes (about 4.24% lower). Full-body glow candidates at 15–24 FPS were rejected in favor of the smaller head halo. No sustained 30-FPS/headroom claim. Recording with held drag, release, mute/unmute, stream shutdown, parked sleep/audio and wake passed with no new checked audio/USB/display/TE/scan faults. An earlier wake/home-capture/USB-start diagnostic interval had five scan deadline misses, without audio/display error counters; the completed repeat added none. That timing event is retained in the evidence and is not root-caused. Actual framebuffer captures were inspected. Native checks include 4,526 layout cases, 4,300 depth/background cases, 240 physics-preservation frames and 210 exact one/two-worker/reference animation frames under sanitizers. Helper 0.2.5 and its permission identity are unchanged. Evidence: `test-results/status-compact-0.11.16/RESULTS.md` (directory retains its first candidate number).

## Microphone response — 0.11.15

The longer native recordings reproduced a real defect missed by first-callback timings: old/new PCM mixed during startup, and a mute transition could smear across about two seconds. The USB path now sends fixed bus-synchronous 16-sample packets, with a bounded fractional ADC-clock resampler, about 60 ms of priming, and USB initialization/interrupt/task on the same core. USB service has priority over touch/capture work. Settings changes apply immediately in RAM; NVS persistence waits until USB recording has stopped and the five-second capture tail has elapsed, avoiding flash stalls in live audio. Capture uses 10 ms DMA blocks with eight descriptors and priority above speaker playback.

Input gain rises by about 18 dB, with an 85 Hz rumble filter and peak limiter. Actual ADC power-up gets a 200 ms transient guard plus 10 ms fade; repeat USB opens do not restart this guard. Normal sleep/audio parking remains.

Final native checks: awake/repeat callbacks 144 / 88 ms; cold ADC callback 144 ms (initial samples intentionally silent during settling). Two known-PCM captures showed clean mute tails of 43 / 41 ms, versus the earlier ~2-second smear. A 32-second speaker/mute/sleep/wake run had zero new capture overruns, USB drops, codec/display errors or clipped samples. Awake presentation averaged 29.48 FPS in that bounded run; no new sustained 30-FPS/headroom claim. Physical test tones measured about 8× the old input amplitude. On September 23, the user completed the live Wispr Flow trial and confirmed “Prompt and clearer.” This verifies the perceived onset/clarity improvement in actual use; exact finger-down-to-first-speech latency is not instrumented.

Helper 0.2.5 was not rebuilt and its Accessibility identity is unchanged. The helper is restored, connected over USB, with keyboard control enabled and “Other focused apps” selected. The existing Accessibility grant is ready. Flow’s explicit Ditto USB selection was verified in its UI. The standalone USB bridge remains running. Evidence and rejected experiments: `test-results/mic-response-0.11.8/RESULTS.md` (final build 0.11.15).

## Home status design — 0.11.7

The home screen now has a compact connection badge at the upper left and a rounded battery bar with integrated percentage at the upper right. The connection uses a USB plug, Bluetooth rune or disconnected plug mark; the battery has proportional fill, low-charge coral, mint charging with a small bolt, and an honest unknown state. Both sit within the measured 50 px safe inset. Clock/date moved down 30 px; the avatar and body physics did not move. The former bottom status text is removed.

Native-size and 300% visual review covered six status combinations, followed by actual device captures. All 4,250 existing/extended layout cases passed under ASan/UBSan, including exact 16/18-row composition matching for status variants. Twenty-second home samples measured 29.77 FPS before and 29.82 after (normal run-to-run variation, not a performance improvement claim). No new display/TE/scan/audio errors or reset were observed in the bounded check. Bluetooth remains disabled as in the recovered 0.11.5 configuration. Final .7 corrects Z/clock spacing; actual sleep capture was inspected. Its short home sample measured 30.33 FPS, with no new checked transport errors or reset. Evidence: `test-results/status-chrome-0.11.6/`.

## Current work — recovery, USB microphone and Ditto Remote

Earlier 0.11.1/0.11.2 failed display-task allocation: the largest internal block was 9,728 bytes, below the required 12,288-byte stack. 0.11.3 reserved the stack early but still starved the second renderer/Bluetooth. 0.11.4 attempted additional RAM savings and reboot-looped. Recovery 0.11.5 reserves the full UI stack early, restores Wi-Fi IRAM optimizations, uses six static Wi-Fi TX buffers, and disables Bluetooth startup. Internal RAM is now approximately 41 KiB free with both render workers active. Rendering/physics quality code was unchanged.

The recovery's emote-plus-scan check averaged 28.16 presented FPS; its fresh seven-second native USB acoustic recording passed with zero audio drops/overruns or display errors and 29.91 FPS over the surrounding interval. These are bounded recovery checks, not sustained 30-FPS/headroom acceptance. Home sleep reached 10% brightness with body/audio parked and small overlays updating; wake and one normal reboot passed. Touch diagnostics still have idle bus deferrals; real touch latency is not newly qualified.

Ditto Remote 0.2.5 lowers the Undo shake threshold from 0.85 g to 0.40 g, with a 1.10-second rhythm window, two opposing reversals, and the original cooldown/insertion guard. The installed helper passes 144 sampled light-shake and five no-Undo motion scenarios in addition to the existing transport/gesture checks. Its connection-symbol/transport/gesture host tests already passed, and the user refreshed the rebuilt app’s Accessibility entry. Native UI confirms keyboard permission ready and enabled control in its scratchpad. Real revised Return, BLE pairing/unplug fallback, secured Wi-Fi throughput and combined workloads remain unverified. Prior user-confirmed Flow recording/insertion/Undo applies to 0.10.12. Wireless microphone streaming is not implemented.

## Previous verified avatar checkpoint

The September 22 guarded/flashed firmware was **0.10.11**, SHA-256 `af70eb1464d344b811787b1dc5cfd93058f1c634bd4809b8db9fd022c8c53356`. The avatar and renderer evidence below remains specific to those older builds.

## Latest retained work — soft skeleton and character gestures

The 0.10.11 open-mouth styling shares the approved dizzy pink fill/dark outline across emotes, physical reactions, speech and sleep. Closed line mouths stay unchanged. It reuses the existing mouth overlay allocation and preserves body physics/face-underlay geometry exactly. Native/device visual checks, sanitizer mouth/eye tests, worker/tiling equivalence and sleep/wake passed with no new tested faults or in-run reset. Short local mean frame work was 32.63 ms Happy, 32.68 ms Giggle and 33.33 ms Surprise (maximum 34.83 ms); sustained FPS/headroom acceptance remains open. Evidence: `test-results/pink-mouth-0.10.11/RESULTS.md`.

The 0.10.10 wink uses a plump rounded five-point star with a creamy center and soft gold halo. Placement, rotation, wink timing and body physics are unchanged. The final shader matches its fuller-shape candidate pixel for pixel while avoiding most square roots. Native/device visuals, patch safety/tiling, exact one/two-worker rendering and touch interruption passed, with no in-run reset or new tested faults. Short local star samples measured 32.67 ms mean / 33.46 ms maximum frame work; this is not a sustained mixed FPS qualification. Evidence: `test-results/ditto-star-0.10.9/RESULTS.md`, final .10 seal. The longer-wink work and earlier stroke candidates remain in `test-results/ditto-wink-0.10.6/RESULTS.md`. Broader rig evidence below applies to 0.10.2.

A five-joint skeleton gives the continuous Ditto skin independent head and hand poses before its existing liquid deformation. Wave, nod, head shake, curious tilt, point, celebration, sulk and giggle are now rigged; the remaining semantic reactions/conversation poses share it. No/Sad have closed squiggly mouths; Wink uses one `>` eye and one dot. Physical reactions and speech retain priority. Sleep cancels and parks the rig. Point has a revised inward reach for the screen margin. The body bind cache adds 31,176 bytes of PSRAM, allocated once.

Native previews and the on-device set were reviewed. Host rig, normal, eye ownership, morph topology, behavior and gravity checks pass. Five ordinary interaction sequences match .47 exactly across 246,984,000 pixels and traces. One/two-worker No frames match exactly. The final device check covered nine emotes, tap takeover, sleep parking and wake, with no new tested display/TE/scan/audio-buffer faults or in-run reset. See `test-results/ditto-rig-0.10.0/RESULTS.md` and `RIG-AND-EMOTES.md`; that evidence directory includes identified intermediate builds.

The 0.10.2 short capture-free local windows measured **29.64 idle FPS** and **29.03–29.46 emote FPS**. Pose/physics/skin work during emotes is about **5.18–5.34 ms**, versus roughly 2.17–2.63 ms for the prior .47 authored emotes. These short windows have no PCM or networking load. **Sustained 30 FPS/headroom remains unmet**; this is not a new full mixed benchmark. The previous .45 dizzy measurements were 27.08–27.48 FPS and are not a .2 qualification. All eight acceptance requirements below remain open.

The existing 2.3-second oval hold, opposing 1.5-second spiral rotations, 13.3% heavier spiral strokes, glossy body, world-gravity material, physical input, panel synchronization and sleep policy remain. Earlier evidence is retained in `test-results/ditto-tuning-0.9.47/RESULTS.md` and `test-results/dizzy-redraw-0.9.45/RESULTS.md`.

## Latest experiment — two palette tiling layouts rejected

The isolated wide **0.9.38** and narrow **0.9.40** layouts matched native pixels and physics but slowed the mixed workload to **25.97 / 25.36 FPS**, versus **27.94 / 27.94** on original .33 controls. Both are rejected. The narrow layout also increased measured whole-core data stalls. Each passed 98.8 million host-pixel comparisons and a separate 2.98-million-pixel actual-S3 kernel check. All four workload runs completed with no new tested display/TE/audio-buffer error or reset, but failed synthetic PCM timing and sustained 30 FPS/headroom. The full original .33 image is restored; source/configuration/artifact seal matches. Details: `test-results/palette-tiles-0.9.38/RESULTS.md`. A lossless packed-palette representation has an offline correctness proof only; firmware performance is untested.

The requested smooth translucent droplet and 96% body opacity are present in .33. Fresh actual-device captures passed: the small sleep overlay animated while body/physics/audio stayed parked, with no new tested display/TE/audio-buffer errors. The continuous tapered contour was inspected at native size and 600%, and the browser preview refreshed from these captures. Evidence: `test-results/droplet-final-review-0.9.33/`. The bridge is running again with sole USB ownership. All eight requirements below remain open in their stated scopes.

## Previous experiment — presenter core move rejected

The isolated **0.9.36** control added a coherent TE timestamp/period snapshot and task-affinity diagnostics with the presenter still on core 0. It measured **30.21 home / 29.90 drag / 27.92 mixed FPS**, with no new tested display/TE/audio-buffer faults, but still failed headroom and the synthetic PCM timing gate (42.61 ms maximum ACK gap). The otherwise identical **0.9.37** moved the presenter to core 1: home fell to **29.80 FPS**, drag to **29.63 FPS**, and the completed drag phase recorded **four scan deadline misses**. The run was interrupted; no completed mixed result is claimed. Neither candidate is retained. The snapshot-only reliability change stays isolated for separate qualification.

The original **0.9.33** full image is restored. Its repeat profile measured **30.21 home / 29.84 drag / 27.93 mixed FPS**, with no new tested display/TE/audio-buffer faults or unexpected reset; synthetic PCM timing passed at 39.43 ms maximum ACK gap. It still fails sustained 30 FPS/headroom: 34.71% of mixed frames met 33.333 ms, none met 25 ms. The droplet, body translucency, lighting, native resolution and physics are unchanged. The restored sleep/wake check also passed at **5.00% combined CPU busy** with parked body/physics/audio and animated small overlays; this is not a current-draw measurement. The root source/artifacts match the baseline seal, and the bridge is running with sole USB ownership. Evidence, source identities, native captures, sampled sensor/scan margins and restore verification: `test-results/presenter-affinity-0.9.36/RESULTS.md`. All eight remaining requirements below still apply.

## Previous experiments — shared lighting table rejected

Two isolated exact-pixel candidates attempted to share per-vertex lighting across tiles. A shared PSRAM table reached **27.74 mixed FPS**; an internal table plus parallel preparation and a 32 KiB data cache reached **27.56 FPS**, versus **27.97 / 27.96** on original .33 controls. The internal version recovered about **17.1 KB free RAM** and raised the recorded minimum to **39,828 bytes**, but regressed throughput. Neither is retained. Each matched 197.6 million host-rendered pixels/body states, cache lifetime/camera contracts passed, and both started cleanly. No new tested device/display/TE/audio-buffer fault or reset occurred. The internal variant failed synthetic PCM timing (57.186 ms maximum ACK gap, two late source slots); the external and restored-control runs passed that timing gate but still failed frame-rate/headroom gates.

The full .33 image and its sealed source/artifacts are restored. The repeat control confirms approximately **5.64% idle on core 0 versus 13.93% on core 1**; the UI and display presenter are both pinned to core 0. That result motivated the presenter-affinity experiment above, which rejected the core move after scan deadline misses. Evidence: `test-results/shared-normal-cache-0.9.34/RESULTS.md` and `NEXT-EXPERIMENT.md`.

## Latest retained work — exact-pixel palette layout

Version **0.9.33** pads each glossy material-table row by one cache line. This adds **16,448 bytes of PSRAM** and keeps all shading values, geometry, physics, UI and panel synchronization unchanged. Two sanitizer-backed comparisons matched **98,793,600 pixels and all tested body states exactly**. Only VERSION and two headers differ from .26; clock and cache settings remain original.

Final measured throughput is **30.19 FPS home / 29.80 injected drag / 27.97 mixed**, a **1.47%** mixed gain over surrounding unchanged controls (27.55 / 27.58). This is useful incremental progress, **not sustained 30 FPS or headroom**: only 34.87% of mixed frames met 33.333 ms and none met 25 ms. Mean free internal RAM is 31705 bytes; recorded minimum remains 7,796. No new tested device/display/audio-buffer/TE error or unexpected reset occurred, but the synthetic PCM timing gate still failed (41.636 ms maximum ACK gap). The smaller-cache padded variant remains rejected. Details, sealed identities, exact-pixel reproduction, final native captures and test limitations: `test-results/palette-stride-0.9.32/RESULTS.md`.

## Previous performance experiments — RAM recovered at a rendering cost

Two isolated cache configurations were measured without changing application, renderer, physics, lighting, assets or any clock. A 16 KiB instruction cache recovered about **16 KiB** but reduced the combined workload from **27.55 to 26.59 FPS**. A separate 32 KiB data cache recovered about **32 KiB**, raising the recorded internal-RAM low-water from **7,796 to 39,828 bytes**, but reduced combined rendering to **26.47 FPS**. Neither is retained. Both passed startup; all profiles had no new tested display/audio-buffer/TE errors or unexpected reset. The data-cache variant passed the synthetic PCM timing gate, but still failed the explicit frame-rate/headroom gates. Separate hardware-counter sweeps found approximately 3–4 percentage points more data stalls with the smaller data cache, while instruction stalls stayed similar. At the end of that experiment, the original .26 configuration was restored, its source/artifact seal matched, and the control sweep passed. Evidence, identities and limits: `test-results/instruction-cache-0.9.30/RESULTS.md`. The next useful question is how to reduce memory traffic or use recovered RAM for renderer data; simply shrinking either cache is a regression.

## Previous performance experiment — measured gain, not retained

An isolated **0.9.29** build raised flash and PSRAM to **120 MHz** with ESP-IDF's temperature-adjusted PSRAM timing. Actual registers confirmed both clocks, and 48 MiB of private-buffer readback had no mismatches. The matched combined-load run improved to **29.25 FPS**, versus **27.54 / 27.55** on unchanged .26 controls: **+6.19%**. However, it still fails sustained 30 FPS/headroom, uses approximately **10.1 KB more internal RAM**, and retains the synthetic PCM timing gap. The intrusive memory probe also recorded eleven microphone overruns; normal workload had zero new tested display/audio-buffer/TE errors. That distinction is preserved. No renderer, shader, physics, UI, input or panel synchronization changes were made. The candidate is not adopted; the full original .26 bootloader/app is restored and its source/artifact seal verified. The exact flash ID is absent from the SDK HPM table, whose warning was retained; room-temperature operation is not thermal or power qualification. Evidence and limits: `test-results/memory-clock-0.9.29/RESULTS.md`.

## Previous performance experiment — rejected

The `row-coverage-0.9.27` experiment tested two isolated candidates; neither is retained. The first recorded triangle bounds for home only. The second also conservatively included the native UI, cutting mixed framebuffer edge scanning from about 2.48 ms to 1.24 ms summed across workers. However, tracking added raster work: **27.49 mixed FPS** versus **27.57 / 27.55** on two unchanged .26 controls, with about 400 fewer internal bytes. Native output and body values matched exactly across 98.8 million pixels; separate compositor and immutable-transfer checks passed. There is no reason to accept this complexity or memory cost without a whole-device gain. The full 30 FPS/headroom and audio-timing goals remain unmet; three of four profiles recorded one synthetic PCM acknowledgement gap over 40 ms. Sources, failed/passed scopes and measurements are in `test-results/row-coverage-0.9.27/RESULTS.md`. The original .26 sealed source/binary is unchanged.

## Previous retained work — audio and incremental capture

Version **0.9.26** removes per-packet microphone JSON allocations and sends normal replies as one framed USB item. The existing JSON protocol is unchanged. In matching 30 s home / 30 s injected drag / 90 s mixed full-rate silent PCM + Wi-Fi scan profiles, microphone-task work fell from **1.82–1.87% to 0.85% of one core**. This saves about one percentage point of one core, not half of total device power. Actual current remains unmeasured.

The same investigation exposed a pre-existing screenshot failure: the original command handler uploaded every row before reading another request, and the concurrent screenshot/audio test recorded **103 microphone-buffer overruns**. The output-only candidate still recorded 104. Capture now transfers one two-row chunk per command-loop iteration, yielding between chunks, while retaining one frozen image and owned request ID. The final image passed three simultaneous screenshot/audio/control captures with **zero overruns and zero malformed records**; 15–16 control replies and 49–52 speaker packets completed during each approximately one-second capture. Busy requests are rejected; timeout and late-publication handling are covered by host checks.

| Final 0.9.26 workload | Presented FPS |
| --- | ---: |
| Home | 30.21 |
| Injected drag | 29.84 |
| Mixed, full-rate silent PCM | 27.56 |

The two unchanged 0.9.20 controls reached 27.40 / 27.42 mixed FPS. The final improvement is approximately 0.52%; **sustained 30 FPS with headroom is still unmet**. Only 29.57% of timed mixed frames finished within 33.333 ms and none within 25 ms. Mean sampled internal free RAM was **31,713 bytes**; startup low-water remains **7,796 bytes**. This release does not solve the RAM minimum.

**Audio timing is still open.** The final mixed run delivered nominal 50/s PCM with no source deadlines missed or new tested device errors, but one acknowledgement gap reached **40.49 ms**, exceeding the 40 ms synthetic gate. Its runner exited with a timing failure. The heavier capture/25 Hz status overlap check also recorded three timing gaps (maximum 43.12 ms), despite correct framing and no microphone overruns. A framing pass is not a clean timing or acoustic qualification.

All rendering, lighting, body physics, input and panel synchronization code remains unchanged. The UI source outside capture transfer is byte-identical to the preceding build. Native captures were reviewed; host tests cover 641 PCM lengths, partial and oversized writes, concurrent message framing, exact screenshot bytes, request lifetime and timeout recovery under ASan/UBSan. The final actual-USB cancellation test passed; old response packets stayed rejected and a new response was accepted. The final sleep check passed: parked body/physics/audio, 11.62 overlay updates/s at 5.07% combined CPU busy, midnight refresh, injected touch/motion wake and a 60-second follow-up. The Counter example patch still applies cleanly.

Evidence: `test-results/audio-wire-0.9.25/`. Its .25 output-only and .26 combined candidates have their own sealed binaries and reports. Earlier .20 status is preserved under `production-before/WORK-STATUS.md`; historical renderer experiments remain documented in their original evidence directories. Neither those historical passes nor this engineering checkpoint finish product acceptance.

## Remaining work

1. **Qualify physical input responsiveness.** Fast path history, prompt IRQ reads and the grabbed-patch follower are implemented and tested with injected input. Real finger/IRQ cadence, pickup wake and optical latency remain unqualified. `TOUCH-LATENCY.md` and `test-results/touch-response-0.9.17/` describe the measured scope.

2. **Reach sustained 30 FPS with headroom.** The current harder mixed profile still fails. Preserve native quality, physics and synchronization while pursuing worthwhile measured improvements. Earlier renderer/transfer experiments that did not improve whole-device behavior were removed. The 0.9.16 command-buffer/stack changes recovered 3 KiB of reserved internal RAM; they did not improve the startup heap low-water mark. Current startup minimum remains 7,796 bytes; the earlier broad JSON stress reached 5,584 bytes.

3. **Qualify digitizer reliability with real contact.** The quiet monitor-mode polling/deferral policy and physical-contact watchdog correction are implemented. The completed 0.9.17 two-hour run had 8,193 failed samples classified as quiet deferrals, 16,450 raw bus errors, and zero non-deferred failures, decode errors, resets or queue overflows. These counters are not hidden and this is not a claim of zero touch errors. Real fingers, IRQ wake and pickup/wake still need qualification.

4. **Finish the complete interface experience.** The local review covered 26 actions and 27 actual captures: settings boundaries, long network names, password insertion/deletion/correction and validation, injected conversation states, extreme drags and sleep/wake. Home is caption-free with the large clock above the character. Real spoken corrections, interruption/failure flows and physical corner/drag appearance remain. See `test-results/ui-review-0.9.12/` and current sleep captures; screenshots do not establish physical panel timing.

5. **Verify secured Wi-Fi end to end.** Scan/edit actions work. `tests/wifi_secure_check.py` is prepared but has not passed against a supplied secured network. Association, wrong-password recovery, saved-network reboot reconnection and controlled router outages still require that network. Do not infer success from scanning.

6. **Integrate actual live AI conversation at the API-key stage.** The provider adapter and live acoustic qualification remain unimplemented. Existing transport/actions support response ownership and reject stale queued audio, action and state callbacks after cancellation. Ninety deterministic dispatch races and separate actual-USB boundary/audio-interruption/port-exclusion checks passed on 0.9.17. They used controlled callbacks and silent PCM, not a cloud conversation. Test real speech, spoken edits, interruption, playback leakage/echo, mute, outages and reconnects after the key is supplied. Initial scope uses the Mac USB bridge.

7. **Complete final reliability and measured power testing.** The completed **0.9.17** synthetic mixed soak ran 7,200.25 s / 214,605 frames / 29.805 FPS with full-rate silent PCM, stable sampled memory and no reset/new display/audio/TE/IMU stall/recovery fault. Only 87.712% of its timed frames were within 33.333 ms and 0.421% within 25 ms, so it also failed headroom. It does not qualify the current binary, physical input, secured networking or live voice. Repeat the final workload, persistence/reconnects and physical wakes; measure actual current and battery runtime. PMIC voltage and charger settings are not current-draw measurements. Parked rendering/physics/audio and animated small sleep overlays are implemented; their CPU measurements do not establish battery life.

8. **Finish the developer handoff against the final accepted build.** The compiled-in app foundation, Counter example, guarded build and immutable checkpoint exporter exist. Exporter/build-provenance fault checks and actual-device host cancellation checks passed. Refresh the final chosen source, firmware, evidence and app example together. An exported checkpoint deliberately records `overall_product_complete: false`; packaging does not close acceptance.

## Evidence and limitations

- Retained earlier face-shader placement: `test-results/face-code-placement-0.9.20/` — A/B/A controls, final production profile, source/machine-code audits, 22 candidate expression captures and 13 production sleep/wake captures. This is a memory gain with a small throughput cost.

- Current S3 span: `test-results/surface-span-asm-0.9.19/` — actual on-chip pixel/depth corpus, reference/candidate/control profiles, machine-code audit and reproducible isolated probe.
- Retained binning optimization: `test-results/pixel-center-binning-0.9.18/` — exact-pixel comparison, sanitizer boundary check, A/B/A profiles, production build/flash/profile and captures.
- Completed two-hour run: `test-results/extended-mixed-soak-0.9.17/soak.json`, `completed-audit.json`, `RESULTS.md`. That process finished; it is not running. Its already-loaded host modules predate later cancellation changes.
- New host behavior: `test-results/post-soak-host-0.9.17/` — actual USB cancellation/audio interruption and exclusion of a second cooperating Scout Device. The serial lock does not exclude arbitrary external flash tools; only one USB owner is permitted.
- Sleep/power policy: `POWER-AND-SLEEP.md`, `LIGHTWEIGHT-SLEEP.md`. The earlier 0.9.16 sleeping-overlay measurement was 4.98% combined CPU busy; it is not a measured battery-life result or current-binary CPU result.
- Previous status is preserved in `test-results/face-code-placement-0.9.20/baseline/WORK-STATUS.md`; older detailed status is in `test-results/pixel-center-binning-0.9.18/WORK-STATUS-before.md`. Earlier packages and test reports remain immutable evidence for their own binaries.
- The generic renderer has an existing fixed-depth overflow near a camera-plane singularity, independently reproduced on the unmodified reference. The retained boundary fixture stays in its supported depth range; the existing Ditto camera is unchanged. Do not count the initial failed unconstrained fixture as a clean sanitizer run.

No API key, owned test-network credentials or measured current/battery runtime have been supplied for their pending qualification steps. The definition of done remains `DEFINITION-OF-DONE.md`.
# USB dictation remote prototype — 0.10.12

The current firmware adds a read-only compact touch/motion endpoint for the
native Scout Remote Mac helper. It leaves Ditto's renderer, body physics,
expressions and sleep policy unchanged. See [FLOW-REMOTE.md](FLOW-REMOTE.md) for
the hold/release, double-tap and guarded shake-to-undo prototype, test results,
permission setup and integration limits. Existing product acceptance gaps below
remain open. The prior 0.10.11 source/firmware checkpoint remains available.
