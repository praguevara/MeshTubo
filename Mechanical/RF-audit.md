# MeshTubo MT1-E • Ebyte integration audit

The selected modules are consistent with the signal map. The two main remaining risks are stencil alignment under A1 and verifying the actual E80 antenna routing and radio initialization on hardware. Avoid substitutions even when the seller uses a common family photograph.

## Module and interconnect checks

| Item | Confirmed from drawings and board | Remaining verification |
|---|---|---|
| A1 | E73-2G4M54LP(15), nRF54L15, 12 × 17.2 mm, onboard PCB antenna. All 36 perimeter positions agree with the mirrored bottom-view drawing after rotation. All seven grounds connected. | Verify supplier land file and lot. LX has an external connector. LP(05) and LP(10) have other processors. |
| A1 central grounds | Pins 37–40 are all GND. Module contacts are 0.95 mm square on 1.4 pitch. PCB copper measures 1.20 square at slightly irregular 1.39–1.42 pitches. Four 0.95 × 0.95 apertures are present in the new paste export. | The smaller apertures reduce solder volume by 37% from full-size printing, reducing float risk while sacrificing alignment margin. See centre ambiguity below. |
| A2 | E80-900M2212S, LR2021, 850–930 MHz plus 2.4 GHz. Correct 26 × 16 body and internal 32 MHz active TCXO. All 24 castellations with 1.27 pitch within groups, positions 10 and 17 omitted and nine ground lands at pin 27 agree. | Reject 400 MHz models, M2213S and M22S variants. Obtain vendor startup code matching the revision and verify RF switch states, TCXO control voltage and startup interval. The crystal frequency alone does not determine the control settings. |
| RN1 | Four isolated 100 Ω paths connect A1.1–4 to A2.3–6. P1.09 is MISO input. P1.10, P1.11 and P1.12 drive MOSI, SCK and NSS. BUSY from A2.7 goes to P1.13. P1.08 controls A2.21 nRESET. | RN1 sits near A1, so its MISO element is at the receiver. Check both ends of all lines under load for edge quality, settling and overshoot. |
| IRQ | A2.23 DIO8 reaches A1.16 P1.07. A1.6 P1.14 separately receives charger INT_N. | Explicitly assign and unmask DIO8 in the LR2021 driver. Verify packet and timeout interrupts, clear behaviour and wake from sleep. Do not rely on defaults or firmware for a different radio. |
| 868 MHz feed | Use the IPEX-1 port beside pin 12, on the pin-1 side, towards negative transverse y. The port by 15 is for 2.4 GHz. PCB lands 12 and 15 have no antenna traces. | Verify the supplied module routes sub-GHz to the fitted connector. A stamp-only routing option cannot feed the J-pole in this build. Establish conducted operation into a suitable 50 Ω fixture before antenna tests. |

### Centre ambiguity

Reading the E73 manual p. 6 dimensions 3.50 and 3.65 as edge gaps gives an inferred centre for pin 38 of (3.125, 0.675) mm relative to A1 on the PCB, versus (3.33, 0.90) drawn. The sketch does not unambiguously define the host land pattern. If that interpretation holds, the nominal module-contact overlap with a host land at 38 is about 82% by area. Two contacts remain of the same ground net even if solder joins them, but irregular solder distribution can lift peripheral signal contacts. Retain the current candidate only for verifying an overlay against the actual module or manufacturer's library. Align the paste and copper if the overlay confirms displacement. Inspect a first assembly for float and hidden joints. This is not a vendor-approved stencil.

### Cable and enclosure

The budgeted UFL-2LPA-068Y2T-A-200 has 1.13 mm cable. Treat cross-manufacturer mating as provisional. MHF I variants can be as tall as 3.0 mm. The tested carriers cover 2.20 and 2.50 mm mated height with an assumed jack centre and shield. Require the exact 2.50 mm maximum envelope or rerun CAD. The curved jacket is 30.8–30.9 mm on the centreline with a minimum sampled bend radius of 6.98 mm. Verify the cable maker's limit, strain relief and connector exit direction before cutting. Dress the braid toward the short leg and core to the long leg. Feed and bend dimensions are tuning starting points. Measure return loss, received packet errors and BLE access with caps, panel, live electronics and representative mast fitted.

### Layout measurements

Run `python rf_check.py ../design/Node.kicad_pcb` from Mechanical with the filled board. The script compares a rectangular pad envelope and pre-drill copper with the earlier project areas. It checks A1, A2, D1 and C30 in the paste Gerber if the associated Engineering/plots folder exists. See RF-pin-map.csv and RF-check.log. For numerical comparison, the original project used plotted copper and the new check reconstructs the same regions from KiCad.

| Measurement | Previous | MT1-E |
|---|---:|---:|
| Host copper under BLE clearance on both layers, mm² | 0 | 0 |
| Top ground in A2 central region | 100% | 100% |
| Top ground between A2 lands | 99.012% | 99.012% |
| Other front copper between A2 lands, mm² | 0 | 0 |
| SPI on bottom under A2 land region, mm | 29.852 | 29.852 |
| Total SPI planar length, mm | 87.950 | 87.950 |
| Opposing ground under SPI | 78.162% | 78.162% |
| Opposing same-net copper under SPI | 19.102% | 19.102% |
| Opposing unrelated copper under SPI | 0% | 0% |

A1's 6.3 × 20 mm host keepout covers the printed antenna side. Ebyte favors avoiding high-frequency routes under the radio and gives a fallback with top ground and bottom routing toward the digital section. The two-layer design uses that fallback under A2. The remaining return gaps, mast proximity, Bluetooth antenna environment and real radio sensitivity warrant measurements. Polygon overlap cannot predict desense, radiation pattern, packet delivery or regulatory compliance.

### References

- Ebyte [E73 LP(15) catalogue](https://www.ebyte.com/product/2769.html) and [E73 series user manual v1.1, pp. 4–9](https://cdebyte.lri.com.br/docs/manual/e73-2g4m-series-usermanual-en-v1-1.pdf).
- Ebyte [E80-900M2212S catalogue](https://www.ebyte.com/product/2922.html), [user manual v1.1, pp. 5–7 and 12](https://cdebyte.lri.com.br/docs/manual/e80-xxxm2212s-lr2021-usermanual-en-v1-1.pdf) and [evaluation board schematic](https://cdebyte.lri.com.br/docs/manual/e80-xxxm2212s-sch.pdf). The evaluation board uses the edge antenna outputs, so it cannot prove the attached cable path.
- [I-PEX MHF I variants](https://www.i-pex.com/product/mhf-I) and [Hirose cable listing](https://www.mouser.co.uk/en/ProductDetail/Hirose-Connector/UFL-2LPA-068Y2T-A-200?qs=sGAEpiMZZMv0DJfhVcWlK%252Bzgcq9Q2ETMnqhGU9LIyEN4Rt5PKYoGMA%3D%3D).
