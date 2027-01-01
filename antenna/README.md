# Antenna

A sleeve dipole for 868 MHz, made from thin coax and a metal tube. It sits at the top of the pipe and covers all directions.

**[Watch how to make it](sleeve-dipole.mp4)** (2.5 minutes, no sound).

| Part | Size |
|---|---|
| Upper wire | **73 mm**. The coax core, or a 2 mm wire or thin tube soldered to it. Start at 78 mm and trim |
| Sleeve | Metal tube **82 mm** long and **8 mm** across, down over the coax. Soldered to the braid at the top, open at the bottom |
| Position | Tip 3 mm below the top of the pipe |
| Coax | About 300 mm of RG178, straight down the middle, with an IPEX-1 plug |

Copper tape on a plastic tube also works as the sleeve.

- **Do not leave out the sleeve.** Stripped coax alone can lose 13 dB.
- **Do not fold the braid tightly back over the jacket.** That loses about 4 dB.
- Plug it into the socket marked **868**, and never transmit without it.

## Tune it

1. Put the antenna on its printed mast and slide it into the pipe, as it will be used. The pipe lowers the frequency by about 1 %. If it goes on a tall metal mast, tune it there.
2. Calibrate a NanoVNA at its own SMA port. Screw on the [SMA to IPEX-1 adapter](../docs/buying.md), snap the antenna's plug onto it and look for the lowest SWR. These plugs wear out after about 30 connections.
3. Trim **only the upper wire** until the dip is at **870 MHz**. Each millimetre raises it by about 5 MHz.

An SWR of 2 or less at 869.5 MHz is good.

The sizes come from [simulation](../simulations/antenna/). No antenna has been built yet.

## Rebuild the video

`node video/render.js sleeve-dipole.mp4` draws [`video/video.html`](video/video.html) frame by frame. It needs Playwright and ffmpeg.
