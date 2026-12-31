# MeshTubo MT1-E controller and repeater integration

**Bench source only.** Use an isolated, current-limited panel simulator and a bidirectional battery emulator. Keep real cells disconnected. The standard build holds charging off. Only the two emulator overlays request current. The main bench profile is 100 mA. The 80 mA comparison profile is a separate build. There is no field charging or TX profile. A software flag cannot check what is plugged in. Use an external interlock, independent current monitoring and a physical way to remove power.

This port matches the active-high PERMIT circuit and TP3 connection in MT1-E. Never flash an older direct-/CE board. Its GPIO polarity is opposite. The build checks the DTS polarity, but cannot identify the PCB. The directory retains the upstream-compatible t20_b3 identifier.

## Decision and trade-offs

| Measured protected BAT | Emulator request |
|---|---|
| History younger than 604,800 seconds or invalidated by a gap | 4.00 V after qualification |
| Full week, minimum below 3.65 V | 4.20 V |
| Full week, minimum 3.65 V to below 3.80 V | 4.00 V |
| Full week, minimum at least 3.80 V | 3.90 V |
| Present voltage at or above the target | Stop. Release this hold 100 mV lower, then require a fresh dwell |
| At or below 3.30 V | Inhibit the load challenge and any rearm |
| Outside 3.00–4.25 V or ADC failure | Latch off |

The ADC sees the protected terminal. A disconnect can leave it floating. The high threshold is an emulator observation limit. It does not qualify a real cell. The 10,080 one-minute minima use 20,160 bytes plus bookkeeping. A sampled TX dip counts. An old low can expire up to a minute early. A reboot loses both history and software latches. Do not rely on reset as a fault-clear protocol. Lowering a setpoint will not actively discharge a cell.

The controller owns every charger access and samples about every five seconds. It reads STAT0, STAT1 and FLAG0, retaining destructive causes before subsequent transfers. TP3 /INT on P1.14 with internal pull-up wakes this owner and vetoes a new arm. The ISR leaves /CE untouched because toggling it can erase a timer cause. Software checks again before and after the rising PERMIT edge. Interruption tests assume the pulse is captured. An input may still change between reads or across a physical switching edge. Status pulses of unknown origin conservatively restart the dwell. Register 06 masks charge phase, ILIM and DPM interrupt pulses. Register 0C must read 0x41 with thermal regulation interrupt masked and PG, TS and battery fault interrupts unmasked. The control loops remain active. Status and event flags remain polled. This avoids software lockout during ordinary tracking in the register model. Verify the physical /INT line while switching SYS_MODE, enabling charge, entering CC/CV, supplement and DPM. A real PG loss must inhibit, even if it recurs on every attempt.

- PV loss, TS stop, COOL, a TS event flag or an unclassified pulse require 60 fresh seconds with PG valid and TS normal before an emulator restart. Reset WARM waits for normal. WARM after the warm-disable setting is unexpected and latches.
- A 10 s gap or a transaction lasting at least 1.8 s discards history, requests stop and requires fresh observations. A Zephyr one-shot timer independently of the monitor thread attempts to lower P2.01 at 10 s from the sample start. This is still the same MCU. IRQ latency, a hung CPU, bad hardware and lost power can defeat it.
- Device ID, I²C, readback, configuration drift, open sensor or HALT, safety timeout, supply/OCP, button, ADC, GPIO, alert setup, failed load challenge and clock reversal errors latch. There is no automatic retry after a confirmed hard trip. Monitor the first cause and the cumulative bit mask over UART. Save the trace before any supervised reinitialization.
- On a fresh enable or live target change the controller lowers PERMIT and verifies CHG_DIS. Before arming, it writes SYS_MODE 01 while stopped, checks the mode, samples BAT 20 times over at least one second, checks the mode again, restores 00, then rechecks the full frame. Supply must exceed 3.30 V under load and stay below the target. Loss of PG can revert the mode and restart the qualification. This **screen needs a guaranteed fixture load of at least 2 mA** throughout the interval, sized against measured hold-up and leakage. Eliminate debugger, UART and other back-feeds. Verify no brownout. A charger falling back to VIN, a failed load or a powered test lead can defeat this test. Software cannot establish cell identity, true raw voltage or continued contact.
- RX cancellation starts when BAT measures at most 3.50 V. Reception is requested again at 3.65 V. The repeater event loop wakes when this policy changes. Cancellation failures retry on a subsequent dispatcher pass. This costs coverage. The complete board must demonstrate the modeled ≤0.60 mA in this state, including idle radio, logging, clocks and conversion losses. No such current is measured here. Low-power cancellation is a driver request and does not prove deep sleep.
- The common LoRa TX method denies both LBT and no-LBT sends. Even after future calibration, voltage-only permission would drop at 3.60 V and return at 3.80 V. These provisional thresholds add at least 100 mV above a proposed 3.50 V rested minimum. Before releasing any TX profile, measure actual BAT sag, verify the resting criterion, require ≤200 mA total burst current and confirm the E80 rail and legal RF settings. Ordinary ADC samples do not certify a rested cell. No direct driver test mode, alternate role or update path is covered.

## BQ25186 interface

7-bit I²C address 0x6A. Require low ID nibble 1 at 0x0C per table 6-22. Its reset caption differs. Wrong ID blocks writes. Confirm the physical ID, masks and 128 µs /INT capture. Treat an absent or disconnected /INT wire as a physical failure that polling alone cannot fully detect. Do not add a generic driver, bus scanner or competing reader on this bus.

| Register | Value | Purpose |
|---|---|---|
| 03 | 28 / 32 / 46 hex, add bit 7 to arm | 3.90 / 4.00 / 4.20 V and PG mode |
| 04 | 85 / 25 / 23 hex | Disabled with 10 mA code / 100 mA bench / 80 mA fallback |
| 05 | 21 hex | Nominal 10% termination, tracking VINDPM, die regulation at 80 °C |
| 06 | 57 hex | 1 A discharge limit code, 3 V battery UVLO, masks for charge phase, ILIM and DPM interrupts |
| 07 | 98 hex | TS automatic, 12 h timer, 2XTMR slowdown for eligible regulation loops, register watchdog 160 s |
| 08 | 4A hex | 200 mA input limit |
| 09 | 00 hex | Push-button and long-press action disabled |
| 0A | 40 hex, temporary 44 hex | SYS 4.5 V, DPPM enabled, temporary BAT supply test |
| 0B | EA hex | Nominal 45/5 °C hot/cold codes, warm disabled, cool 20% hardware setting |

The 100 mA and 80 mA bench profiles select nominal 10 mA and 8 mA taper thresholds. These are programmed percentages. Neither actual taper nor CV completion is demonstrated. Changing the termination percentage does not relieve peak constant-current stress. The fallback trades charging speed for current-trip margin. There is no automatic transition between profiles. TS bands cannot measure FET temperature or sense-path voltage. The 2XTMR extension does not apply to precharge or TS_COOL. The voltage hold may stop earlier. The longer timer retains a timeout but increases exposure time. DPM, supplement intervals and /CE transitions change elapsed timing. Every charger transaction can refresh the register watchdog. Capture real current and /CE, /PG and TS on a common timebase, including fixed PERMIT, charger-only reset, lost PG veto and delayed interrupt service. A missing PG veto plus held PERMIT admits reset behavior. The negative control demonstrates this dependency.

**Charge-current qualification.** The BQ29737 earliest charge-current trip magnitude is 35 mV across its specified temperature range and 40 mV at 25 °C. With 110 mA and a stressed 285 mΩ sensed return (130 mΩ pair, 125 mΩ shunt and 30 mΩ extra), the drop is 31.35 mV. A further 3.65 mV would consume the margin. A 2.2 kΩ +1% series resistor develops this drop at about 1.64 µA. The discharge-fault recovery sink specified in TI §8.4.4 is not a guaranteed normal charging bias. Measure the actual V− relative to VSS, the drop across R22, FET drive and CC maximum over temperature and load. The 100 mA setting is for qualification. It does not certify the stressed return. See the latest power study for the selected components and sense routing.

**Thermal limit.** TS remains active in hardware. A detached bead can read normal. No degree value for air or cell temperature can be inferred from TS bands or the nRF die sensor. Neither correlates automatically to the cell center. Use separate calibrated center and air instruments, and require a verified independent cutoff if credible loss of contact cannot be bounded. Pilot release requires real chemistry, probe, tolerance, cold start, cutoff, termination and fault qualification.

## Reproduce

From this directory run the following. The host suite uses Python 3, C11, C++17 and the undefined-behavior sanitizer. No internet is needed.

```sh
./run.sh
python3 tests/check_pins.py ../Engineering/net.xml
./check-source.sh /absolute/path/to/clean/upstream/tree
```

The optional source check copies an existing source tree from Pins.csv to a private temporary directory. It verifies both patches and checks board manifests. The last run is recorded in source-checks.txt. The portable core alone was also compiled to an ARM object using Zig 0.17.1. No target firmware was linked or flashed.

```sh
for ma in 100 80; do
  zig cc -target thumb-freestanding-eabi -mcpu=cortex_m33 -std=c11 -O2 -Wall -Wextra -Werror -DT20_CHARGE_MA=$ma -It20_b3 -c tests/arm.c -o "/tmp/mt1-arm-$ma.o"
done
```

The logs in results.txt cover both 100 mA and 80 mA, controller faults and history, mocked Zephyr board calls, radio decision fragments extracted from tx-guard.patch and telemetry excerpts from both pinned source trees. These tests substitute synchronous byte registers and callback events for analog and asynchronous behavior. They do not measure scheduling, EMC, delivered RF, consumption, safety or charge current.

## Repeater build and service

Use a fresh pinned tree from Pins.csv with its matching Zephyr workspace and vendor patches. Set FW to the absolute path of this directory and run from the upstream root. The radio patch is required to link this repeater port. Apply the telemetry patch for the extra channels.

```sh
set -eu
test ! -e zephcore/boards/nrf54l/t20_b3
cp -R "$FW/t20_b3" zephcore/boards/nrf54l/
git apply --check "$FW/telemetry.patch" "$FW/tx-guard.patch"
git apply "$FW/telemetry.patch" "$FW/tx-guard.patch"
python3 zephcore/scripts/board_manifest.py check
west build -d mt-inhibit -b t20_b3/nrf54l15/cpuapp zephcore --pristine --no-sysbuild -- -DEXTRA_CONF_FILE=boards/common/repeater.conf
```

Only in a separate, supervised emulator setup with an independent interlock, use a distinct build directory.

```sh
west build -d mt-emulator -b t20_b3/nrf54l15/cpuapp zephcore --pristine --no-sysbuild -- -DEXTRA_CONF_FILE=boards/common/repeater.conf -DEXTRA_DTC_OVERLAY_FILE="$FW/battery-emulator.overlay"
```

For the 80 mA comparison use battery-emulator-80.overlay instead and a separate mt-emulator-80 directory. Do not combine overlays. Verify the reported profile_mA and ICHG readback before connecting test power. The standard inhibited image prints the profile setting with emulator=0 and keeps CHG_DIS set.

Inspect final DTS, Kconfig and link map. Verify active-high P2.01 at the pad, actual /CE at TP1 and current from initial power through reset. P1.02 and P1.03 use 100 kHz TWIM22 with NFC GPIO reuse requested. Verify the physical pin configuration and nRF silicon revision. P1.04 uses eight 12-bit samples and nominal 3:1 divider scaling with one second of boot settling. Check gain, offset, acquisition and settling under load. Verify DIO8, SPI mode and 4 MHz clock, TCXO 2.2 V and 10 ms startup with the fitted E80. Multi-SF reception is unqualified.

Use protected-side J2 with SWD. Pins 1–5 are reset, protected GND, SWDIO, SWCLK and reference sense. Never bond CELL_N to GND or inject power from the debugger. TP5 TX and TP6 RX are configured at 115200 baud and 3.3 V. Confirm access in the service fixture with the holder fixed. Verify erased-board recovery and fail-safe reset without depending on removing the cell. The repeater role has Bluetooth disabled and no OTA slots or tested update bootloader. Plan wired service.

## Telemetry

The authenticated environment response reads a cached snapshot. A pending interrupt, expired permit or sample age of 10 s suppresses extra fields. Existing channel 1 is the board battery reading and MCU die temperature. Channels 20–23 report rolling minimum, requested setpoint, covered minute buckets and verified register voltage. Channels 24/25 are raw STAT0/1. Channel 26 is the first fault index from bq.h. Channel 27 reports 0 unconfirmed, 1 stop read back, 2 emulator permission. Channels 28–30 give PG, charge phase and TS band (0 normal, 1 hot/cold, 2 cool, 3 warm). A stop readback is not a current measurement. Over-air delivery is deliberately unavailable in this TX-blocked build.

## Sources

- [TI BQ29737, SLUSBU9I](https://www.ti.com/lit/ds/symlink/bq2973.pdf) device comparison and sections 6.5–6.7 and 8.4.
- [TI BQ25186, SLUSF69A](https://www.ti.com/lit/ds/symlink/bq25186.pdf) sections 6.3.5 and 6.3.13–15 and tables 6-10 to 6-22.
- [Zephyr Nordic NFCT v2 binding](https://docs.zephyrproject.org/latest/build/dts/api/bindings/net/wireless/nordic,nrf-nfct-v2.html).
- Pinned ZephCore and ZephtaCore trees in Pins.csv. Adapted port and test excerpts include their licenses. OpenOCD configuration uses LICENSE-Apache.

## Winter research

tests/winter.c is a host-only decision experiment. It requires hypothetical independent temperature, load, contact and age inputs that the PCB cannot establish internally. It caps the seasonal request at 4.00 V, checks for loss of thermal reference, and enforces 60 s stable per band. A hardware half-current setting would use 0xE8 for HOT 45, COLD 5, COOL 50% and WARM disabled. COOL reduction alone leaves voltage unchanged. The production candidate does not enable this experiment. No 50 mA COOL profile should be applied to a cell on the strength of the model. The real board still pauses in COOL.
