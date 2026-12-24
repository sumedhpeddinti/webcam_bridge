# Light trigger hardware

A board and wall-mountable case for the ESP32 and BH1750 light sensor. The pins match the firmware (SDA GPIO 21, SCL GPIO 22).

![Board](images/pcb-3d.png)
![Layer by layer](images/layer-by-layer.gif)
![Case](images/enclosure-exploded.png)

## Status

Design v1.0. **It has not been built yet.** KiCad's electrical and layout checks report 0 issues, the board matches the schematic, and the printed parts were checked in 3D against the board model. Order a small batch first, and check the first board's 3.3 V supply before connecting anything else.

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

KiCad has no 3D model for a few parts (such as the USB-C socket). The simple shapes in `3dmodels/` stand in for them in the pictures and the STEP file. They show size and position only.

## Connections

| Connector | Goes to |
|---|---|
| J1 | USB-C, power and programming |
| J2 | GY-302 (BH1750) module plugs in here: 3V3, GND, SCL, SDA, ADDR |

Compare the pin names on your sensor module with the board before plugging it in. The light-sensitive side must face up, towards the window in the lid.

A clear cover changes the reading. After fitting the case, check the measured lux and adjust `THRESHOLD_LUX` and `RESET_LUX`.

## Security

This repository is public and contains an n8n webhook address in the code and in the file `kaat`. Anyone can trigger it. Create a new address in n8n and keep it out of the repository.

## Printing and assembly

PLA or PETG, 0.2 mm layers. Print the base as it is and the lid top side down. Close it with 4 countersunk M3 x 25 mm screws, which cut their own thread in the base. The lid has a 20 x 16 mm step for a clear or frosted plastic cover, and the base has two keyholes for hanging it on a wall.
