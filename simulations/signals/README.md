# Signals and noise

**The tracks are clean and radiate far below the limit. The one real effect: traffic between processor and radio raises the receiver's noise while it runs.** The firmware leaves that bus quiet during a packet, and must keep doing so.

## Results

| Question | Result | Limit |
|---|---|---|
| Clock overshoot at the radio | Under 0.01 V | 0.3 V |
| Noise coupled onto chip select, busy | 0.04 V, 0.01 V | 0.99 V |
| Data to the radio at 8 MHz, setup and hold | 61 and 60 ns | 15 ns |
| Data from the radio at 8 MHz, time left | 38 ns | About 18 ns assumed |
| Same at 16 MHz | 7 ns, so it does not work. These pins stop at 8 MHz anyway | |
| Clock and data out, heard at the antenna | −128 to −119 dBm | Noise is −120 dBm |
| Data in, heard at the antenna | −104 to −95 dBm, up to 25 dB over the noise. Low confidence | Noise is −120 dBm |
| Serial port and sensors, heard at the antenna | −133 dBm or less | Noise is −120 dBm |
| Radiated, bus running non-stop, 0.5 m panel lead | 27 dB below the limit | EN 55032 class B |
| 22 dBm transmission picked up by a clock track | 0.2 to 0.5 V | 0.99 V |

![Waveforms](results/waveforms.png)
![Noise at the antenna](results/receiver.png)
![Radiated level](results/emissions.png)

## What follows

- **Do not poll the radio while it receives.** One short status read costs 2-3 dB on one symbol. Non-stop polling would hurt range. To check on a real board, receive a weak signal with and without polling and compare the lost packets.
- **Thermistor leads can act as an antenna.** Near 80 mm they pick up most, and the charger may pause until the transmission ends. It recovers alone.
- **Read the cell voltage when not transmitting.**

## Checks on the method

- The track solver is within 1 % of the microstrip formula, and within 2 % of the coplanar one for thin copper.
- A half-wave dipole gives 73.5 Ω and 2.14 dBi. Theory gives 73 Ω and 2.15 dBi.
- Bad designs are caught: a 50 cm line rings enough to clock twice, removing the ground raises the noise at the antenna by 17 dB, and cutting it under the clock fails the radiation limit by 31 dB.

## Assumptions

- From datasheets: processor edges of 4 ns, and the radio's 18 ns delay and 15 ns setup and hold.
- **Guessed:** the radio's output edge of 1 ns and 40 Ω. The "data in" figures depend on it.
- The antenna lies between 50 mm away and fixed to the end of the board. The real one is nearer the first.

Not simulated: noise inside the two modules, transmitter harmonics, static discharge and Bluetooth. This is not a compliance test.

## Run it

`./run.sh` takes about half an hour. It needs KiCad 10's Python, ngspice, [openEMS](https://www.openems.de/), and `numpy scipy matplotlib pillow PyNEC`. The logs in [`results/`](results/) hold every number.

| Script | Job |
|---|---|
| `geom.py` | Reads tracks and ground from the board file |
| `field2d.py` | Impedance and coupling of the tracks |
| `spice_si.py`, `spice_ctrl.py` | Waveforms, and the bad case with no ground |
| `fdtd.py`, `nec.py` | Coupling to the antenna, thermistor leads |
| `nec_emi.py` | Radiation from the leads |
| `analyse.py` | Noise, limits and pictures |
