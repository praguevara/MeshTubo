# Settings

Connect a 3.3 V serial adapter to J3 at 115200 baud, its TX to RX and its RX to TX, with GND. **Never use 5 V.** After the first setup you can change settings over the radio with the password.

## A new repeater

The radio values are examples. Every node in a network must use the same frequency, bandwidth and spreading factor, so ask your local group.

```
set name Hilltop-1
password your-password
set radio 869.618,62.5,8,8
set dutycycle 10
set tx 22
set lat 40.0
set lon -4.0
set lowbatt on
reboot
```

`set lowbatt on` matters. It stops repeating below 3.3 V and switches the radio off below 3.2 V, until the cell is back at 3.6 V. Without it, transmitting with an almost empty cell resets the processor.

In the band from 869.4 to 869.65 MHz, European rules allow 500 mW radiated with the transmitter on for at most 10 % of the time. With 22 dBm and this antenna the node radiates about 160 mW. Check the rules where you install it.

## Useful commands

| Command | Use |
|---|---|
| `neighbors` | Repeaters heard nearby |
| `stats-core`, `stats-radio` | Counters and radio state, over the serial port only |
| `get lowbatt` | Low-battery limits and the cell voltage now |
| `set adc.multiplier target 3900` | Corrects the voltage reading. Put in the millivolts your meter shows |
| `set extra.sf 9` | Also listens on spreading factor 9. Each extra one must be higher than the main one. It still repeats only on the main one: [joining two regions](../firmware/#joining-two-regions-with-different-spreading-factors) both ways needs custom firmware |
| `set flood.max 10` | Longest path, in hops, that it repeats |
| `set guest.password ...` | Closes guest access, which is open to anyone until you set this |
| `advert` | Announces the node to the network |
