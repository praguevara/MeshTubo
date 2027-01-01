# Ordering the boards from JLCPCB

JLCPCB makes the boards and fits the small parts. You solder the two radio modules yourself, because JLCPCB does not stock them.

| File | Upload it as |
|---|---|
| `MeshTubo-v1.0-gerbers.zip` | The board |
| `MeshTubo-v1.0-bom.csv` | Parts list |
| `MeshTubo-v1.0-placements.csv` | Placement file |
| `processor-stencil.zip` | A separate small stencil |

## Steps

1. Upload the Gerbers. Choose 2 layers, 1.6 mm, **green**, 10 pieces, **ENIG**. Economic assembly has ENIG only in green. Turn on "Confirm production file".
2. Turn on PCB Assembly: **Economic**, top side, 10 pieces, and turn on "Confirm parts placement". Expect an X-ray fee of about $16 for the charger, whose pads are hidden.
3. **Ask their support before paying:** "20 x 100 mm board, Economic assembly, no rails. Connectors J1 and J2 are flush with the short edge, and J4 and seven small parts are 0.6 to 2.1 mm from the long edges. Accepted? If you must add rails, please remove them before shipping." [Their capabilities page](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) says that Economic assembly needs no rails, but their terms ask for 2.5 mm between parts and the edge. If they refuse only J1, J2 or J4, leave those out. J1 and J2 are easy to solder yourself, and J4 is optional.
4. Upload the parts list and the placement file. All 19 part types should match. A1, A2, J3 and TH1 are left out on purpose.
5. In the placement preview, turn the board so J1 and J2 are at the top, and check that every part sits centred on its pads:
   - U1's dot is at the lower right, beside the dot on the board.
   - U2 has its three-leg side on the left, U3 on the right.
   - The line on D1 is at K, on the right. The + and − above D1 belong to J1.
   - J1 and J2 open toward the top edge, J4 toward the left edge.
6. Put this in the order remarks: "D1: cathode band faces RIGHT, toward K, with J1 and J2 at the top. The + and − above D1 belong to J1."
7. Add the stencil: 60 × 60 mm, 0.12 mm thick. It prints paste on the processor module, not on the board.
8. For delivery choose Global Standard Direct Line, which collects VAT and import charges at checkout. DHL, FedEx and UPS can add €15 or more.
9. Repeat step 5 on the file they send you to confirm. The web preview is only a guide.

When the boards arrive, start with [the first test](../../docs/testing.md#1-bare-boards-no-cell). The module pads have no paste, so they arrive flat.

Order ten at once. Most of the price is fixed fees, so five boards save only about €16.

## Rebuild the files

```sh
python3 export.py     # Gerbers, parts list and placements. Then compares the ZIP with the checked plots
python3 stencil.py    # stencil
```

Do this after any change to the board, once [the checks](../#check-it) pass. `export.py` also corrects the angles of U1, U2, U3, J1 and J2, which KiCad and JLCPCB count differently. Both need KiCad 10 and Python with `gerbonara`.
