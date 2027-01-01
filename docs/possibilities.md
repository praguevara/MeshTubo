# What else the node could do

None of this is built or tested. The board already allows all of it, so it needs firmware or a small module, not a new board. The repeater uses about a fifth of the storage and a third of the memory.

## Firmware only

| Feature | What it gives | Notes |
|---|---|---|
| Watchdog | Restarts a frozen node by itself | [Not in the firmware yet](../firmware/#what-it-does-not-do-yet). Worth doing first |
| Charger restart | Keeps charging after the charger's 6-hour limit, in weak winter light | [Needs safety limits](../firmware/#what-it-does-not-do-yet). Worth doing first |
| Bluetooth updates | New firmware from a phone at the foot of the pole | ZephCore has this only for other chips |
| Charge limit by radio | A lower limit in summer, a higher one in winter | The processor can switch the charger off early. It can never go above the limit that [R1](../board/#change-the-charge-limit) sets |
| Joining two regions | Repeats both ways between two spreading factors | [How it would work](../firmware/#joining-two-regions-with-different-spreading-factors) |
| Health alerts | A message when the cell is low or has not charged for days | The cell voltage can already be read by radio |
| Saving power | Less transmit power and fewer announcements as the cell empties | |
| Listening in bursts | The radio is off about half the time | Already there: `set rxduty on`. It can miss nodes with older firmware |

## With a module

| Module | Connects to | Notes |
|---|---|---|
| **Accelerometer**, such as an LIS3DH with a Qwiic plug | J4 | For a "node moved" alert. Uses almost no power. Remove the module's power light |
| **GPS**, a small 3.3 V serial module with its own antenna, such as a u-blox M10 | J3: 3V3, GND, TX, RX | For finding a stolen node. Must sleep almost all the time. ZephCore supports GPS in repeaters, but this board's definition needs it added |
| **Weather sensor**, such as a BME280 or SHT4x | J4 | Needs a vented place outside the pipe to read the real air temperature |

Each J4 module must bring its own pull-ups.

### An alert when the node is moved

1. The accelerometer remembers the node's normal angle.
2. If the angle changes by more than about 20° and stays changed, the node sends a message. Reacting to every vibration would give false alarms in the wind.
3. With a GPS, it also sends its position, and repeats it while it moves.

- ZephCore sends alerts only from its sensor build, which does not repeat. That code has to be added to the repeater.
- J4 has no interrupt wire, so the processor has to ask the accelerometer every few seconds.
- A GPS takes the serial port on J3. After that, change settings over the radio with the password.
- It works only while another node can hear it and the cell is plugged in.
- Inside the pipe, a GPS sees about half the sky. Test it before you rely on it.

**Space:** the free place is in front of the mast, just above the board, for a module up to about 20 mm wide. This is an estimate. The cable path is not checked, and the mast needs a small clip.

## With a second antenna

The radio also does LoRa at 2.4 GHz, up to 12 dBm, from its other socket. Two hilltops could share a fast link, but the radio cannot listen at 868 MHz meanwhile.
