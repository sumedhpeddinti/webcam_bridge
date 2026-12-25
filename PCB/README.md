# Light trigger hardware

A board and wall-mountable case for the ESP32 and BH1750 light sensor. The pins match the firmware (SDA GPIO 21, SCL GPIO 22).

![Board](images/pcb-3d.png)
![Layer by layer](images/layer-by-layer.gif)
![Case](images/enclosure-exploded.png)

## Status

Design v1.1. **It has not been built yet.** KiCad's electrical and layout checks report 0 issues and the board matches the schematic. Heat, electrical noise and radio range have not been measured. Order a small batch first, and follow "First power-up" below.

## Files

| Path | What it is |
|---|---|
| `lux-trigger.kicad_pro` | KiCad 9 project (schematic and board) |
| `lux-trigger-schematic.pdf` | Schematic to read without KiCad |
| `fab/lux-trigger-gerbers.zip` | Upload this to the PCB manufacturer |
| `fab/lux-trigger-bom.csv` | Parts list |
| `fab/lux-trigger-positions.csv` | Part positions for machine assembly |
| `fab/lux-trigger.step` | 3D model of the board |
| `enclosure/*.stl`, `*.step` | Printable case, and editable versions |

## Ordering the board

2 layers, 1.6 mm, 1 oz copper. Smallest track and gap 0.15 mm, smallest drill 0.3 mm.

Notes for assembly:

- Do not swap the 3.3 V regulator (U3, `TLV1117LV33`) for an AMS1117. The AMS1117 is not specified for the ceramic output capacitor used here.
- The 10 uF tantalum capacitor next to U3 is polarized. Its resistance absorbs the voltage spike when USB is plugged in, so do not replace it with a ceramic one.
- The pad under the ESP32 has open 0.3 mm vias. Ask the assembler to check the solder paste for it.
- Check the parts list against stock before ordering. Pin headers and terminals have no fixed part number where any standard 2.54 mm part fits.

KiCad has no 3D model for a few parts (such as the USB-C socket). The simple shapes in `3dmodels/` stand in for them in the pictures and the STEP file. They show size and position only.

## First power-up

1. Before power, measure between 3V3 and GND with a multimeter. It must not be a short.
2. Power the board from USB with nothing else connected. Use a supply with a current limit of about 0.5 A if you have one.
3. Check for 3.2 to 3.4 V on 3V3, and that no part gets hot.
4. Check the sensor's pin names against J2, then plug it in.

## Connections

| Connector | Goes to |
|---|---|
| J1 | USB-C, power and programming |
| J2 | GY-302 (BH1750) module plugs in here: 3V3, GND, SCL, SDA, ADDR |

Compare the pin names on your sensor module with the board before plugging it in. The light-sensitive side must face up, towards the window in the lid.

A clear cover changes the reading. After fitting the case, check the measured lux and adjust `THRESHOLD_LUX` and `RESET_LUX`.

## Security

The Wi-Fi details and n8n webhook address go in `include/secrets.h`, which git ignores. Anyone who has the webhook address can trigger it, so keep it out of the repository.

## Printing and assembly

PLA or PETG, 0.2 mm layers. Print the base as it is and the lid top side down. Close it with 4 countersunk M3 x 25 mm screws, which cut their own thread in the base. The lid has a 20 x 16 mm step for a clear or frosted plastic cover, and the base has two keyholes for hanging it on a wall.
