# Production Site Reference Guide

Dec 7, 2026 · @Yaharu

## How to use this doc

Every object we build for the production site starts from a real, citable reference, never from guesswork. This doc is where those references live, so you and Claude look in the same place before building anything.

The rule we follow is simple:

1. **Pick the object** from the object list below.
2. **Open its reference** (a manufacturer catalogue page or a standard) and read the real dimensions and moving parts.
3. **Build a generic model** at that size class. We copy the *type and size*, never a brand's look, logo or name. That is how the repo already treats IKEA and kaiserkraft.
4. **Cite the reference** in the object's `NOTICE.md`, then tick it off here.

This is a living doc. When we find a better source, a dimension turns out wrong, or we build an object, we update it here first. Comment on any line you disagree with.

## How the repo cites references today

Each object's `NOTICE.md` carries one line, `Typology reference: <url>`, and says the source was used only for the kind of object and its size class. Nothing is copied from the product itself. When no single product fits, the notice says `generic … typology (no product reference)` instead; we want to avoid that from now on.

| Repo area | Reference used today | Objects |
| --- | --- | --- |
| Wardrobes, storage, office | [IKEA storage systems](https://www.ikea.com/de/de/cat/aufbewahrungssysteme-46052/) | #001–#030 |
| Kitchens | [XXXLutz kitchens](https://www.xxxlutz.de/kuechen-C41) | #100–#132 |
| Power tools | [Würth e-shop](https://eshop.wuerth.de/Produktkategorien/Elektro-Maschinen/14015004.cyid/1401.cgid/de/DE/EUR/) | #046–#071 |
| Welding, joining | [DirectIndustry](https://www.directindustry.de/cat/montage-schweissen-kleben-N.html) | #072–#099 |
| Warehouse, hazmat | [kaiserkraft warehouse](https://www.kaiserkraft.de/company/uebersichtsseite-lager/w/category_warehouse/) | #133–#150 |
| Pallet | [EUR-pallet (Wikipedia)](https://en.wikipedia.org/wiki/EUR-pallet) | #163 |
| Robot cell items | none (generic) | #154, #164–#169 |

**Conventions a new object must follow** (from `objects/articulated/PROMPT.md`):

- Units are metres, Z up, front facing −Y. The origin sits on the floor at the centre of the footprint.
- Each folder holds `model.blend`, `model.urdf`, one `assets/<link>.glb` per moving part, `README.md`, `NOTICE.md` and two renders (closed and open).
- Names are snake\_case: links `<slug>_<part>`, joints `<slug>_<part>_joint`. Ids are three digits and never reused; the next free id is **#191**.
- A new object counts as a duplicate if its type and moving parts match an existing one and every dimension is within ±15%.
- Environments (like `environments/aicor_medical_lab/`) combine a room URDF with placed objects in `scene.json`.

## Reference sources

We use three kinds of source, and each answers a different question. A **catalogue** tells us what an object is and how big it is. A **standard** tells us where objects may stand relative to each other. A **3D library** only helps us see shapes and materials; we almost never ship its files.

### Catalogues: what the object is and how big

These are manufacturer or dealer pages that list real products with measured dimensions. We copy the type, the moving parts and the size class, never the brand styling.

| Source | Good for | Notes |
| --- | --- | --- |
| [kaiserkraft export catalogue](https://www.export.kaiserkraft.com/workbenches-workstations/workbenches/workbench/standard-model/p/M1495269/) | Workbenches, shelving, cabinets, trolleys, safety items | Already used for #133–#150. Pages list W × D × H, worktop thickness and load. First choice for factory furniture. |
| [SSI Schäfer pallet racking catalogue (PDF)](https://www.ssi-schaefer.com/resource/blob/1237198/95480ac95cf399ed954157e412ea42c6/pallet-racking-systems-dam-download-en-15750--data.pdf) | Pallet racking: frame depths, beam lengths, level heights | Full tables of standard sizes, so we can pick a real configuration. |
| [EPAL Euro pallet](https://dk.epal-pallets.org/load-carriers/epal-euro-pallet) | Pallets | The official pallet spec. Every rack, truck and aisle is sized around it. |
| [Linde E25 forklift datasheet (PDF)](https://www.linde-mh.com/media/Datasheets/EN_ds_e25_e35_ex_1252_25_en_c_0323_view.pdf) | Forklift size, turning radius, aisle width | Forklift datasheets follow the VDI 2198 format, so every brand lists the same fields. |
| [Haas VF-2 layout drawing (PDF)](https://www.haascnc.com/content/dam/haascnc/pdp_feed/mld/VF-2-2SS-2TR_MLD_11_2021.pdf) | A CNC machining centre footprint and service clearance | Machine makers publish "machine layout drawings"; these are the best source for big machines. |
| [Optimum OPTIdrill B 34H](https://www.stuermer-machines.com/product/metalworking-machines-press/optidrill-b-34h-3020333/) | Floor-standing pillar drill | Typical small workshop machine with clear dimensions. |
| [Troax safeguarding guide (PDF)](https://troax.com/app/uploads/Brochure-Guide-to-better-safe-guarding_EN_2025.pdf) | Machine guard fencing: panel heights, posts, mesh | Also explains the safety-distance rules behind fence height. |
| [Bosch Rexroth CAD downloads](https://www.boschrexroth.com/en/gb/downloads/cad-files) | Aluminium-profile workstations, conveyors | Real CAD by part number; use it to read dimensions, not to ship. |

### Standards: where things may stand

Standards turn a pile of objects into a believable factory. They give aisle widths, clearances and markings. Most are German workplace rules (ASR) because the repo's catalogues are German; EU equivalents exist.

| Standard | What it fixes | Where we read it |
| --- | --- | --- |
| ASR A1.8 Traffic routes | Walkway, forklift route and side-aisle widths | [BAuA page](https://www.baua.de/DE/Angebote/Regelwerk/ASR/ASR-A1-8), summary at [Forum Verlag](https://www.forum-verlag.com/fachwissen/arbeitsschutz/asr-a1.8:-gangbreiten-und-laufwege-/) and [umwelt-online](https://umwelt-online.de/recht/arbeitss/arbst.vo/arbst.rl/a1_8.htm) |
| ASR A1.3 / ISO 7010 Safety marking | Floor line colours and widths, hazard stripes | [boxic24 floor marking guide](https://boxic24.com/english/ratgeber/floor-marking-guide) (supplier summary) |
| ASR A2.2 Fire protection | Extinguisher height and spacing | [CWS guide](https://cws-fire-safety.com/en/news/hang-fire-extinguishers-guide) |
| EN 15620 / EN 15635 Racking | Rack clearances and tolerances | [Mecalux warehouse manual](https://www.mecalux.com/warehouse-manual/warehouse-design/forklift-aisle-width) (the standard itself is paid) |
| ISO 13857 / ISO 14120 Guards | Fence height vs. distance to the hazard | [Troax guide](https://troax.com/app/uploads/Brochure-Guide-to-better-safe-guarding_EN_2025.pdf) |
| ISO 14738 Workstation ergonomics | Work surface heights | [MSD Prevention summary](https://www.msdprevention.com/resource-library/standing-workstation-height-manual-tasks) |

### 3D libraries: what we may reuse

Our repo is BSD-3 licensed, so anything we put in it must be redistributable. That rules out most free CAD. Use these to look at shapes, or for textures, and check the licence of each asset.

| Library | Licence | Can we ship its files? |
| --- | --- | --- |
| [Poly Haven](https://polyhaven.com/license) | CC0 for all models, textures and HDRIs | Yes, no credit needed. Best for floor, metal and concrete textures and lighting. |
| [Sketchfab](https://sketchfab.com/blogs/community/refine-downloadable-model-searches-with-new-license-filters) | Per model: CC0, CC BY, BY-NC, BY-ND, BY-SA | Only CC0 freely; CC BY with credit; never NC or ND. |
| [GrabCAD](https://help.grabcad.com/article/246-how-can-models-be-used-and-shared) | Creator keeps rights | No. Commercial use needs the creator's permission. Look only. |
| [TraceParts](https://www.traceparts.com) | Manufacturer-owned CAD, free download | No redistribution terms published. Read dimensions only. |

In short: we **build our own meshes**, sized from catalogues, placed by standards, and only borrow CC0 textures.

## Object list for a basic production site

A basic production site needs about 20 object types, and the repo already has 14 of them. So the real gap is 7 new objects, listed first. Sizes are W × D × H in mm, read from the linked reference.

### New objects to build

| Object | Size W × D × H (mm) | Moving parts | Reference |
| --- | --- | --- | --- |
| Workbench with drawers and cupboard | 1500 × 750 × 840, 40 mm beech top | 2 drawers (100 mm), 1 door | [kaiserkraft workbench](https://www.export.kaiserkraft.com/workbenches-workstations/workbenches/workbench-modular-system/2-drawers-1-door/p/M11715096/) |
| Euro pallet, empty (built as #186) | 1200 × 800 × 144 | none | [EPAL](https://dk.epal-pallets.org/load-carriers/epal-euro-pallet) |
| Counterbalance forklift, 2.5 t | 3324 long × 1179 wide × 2181 high (mast down); forks 1004 long | mast lift, fork carriage, steering, wheels | [Linde E25 datasheet](https://www.linde-mh.com/media/Datasheets/EN_ds_e25_e35_ex_1252_25_en_c_0323_view.pdf) |
| Vertical CNC machining centre | 3137 × 2389 × 3064 | sliding doors, table X/Y, spindle Z, control pendant swing | [Haas VF-2 layout](https://www.haascnc.com/content/dam/haascnc/pdp_feed/mld/VF-2-2SS-2TR_MLD_11_2021.pdf) |
| Floor-standing pillar drill | 918 × 585 × 1895; table 420 × 400 | quill (160 mm), table height and swivel, feed handle | [OPTIdrill B 34H](https://www.stuermer-machines.com/product/metalworking-machines-press/optidrill-b-34h-3020333/) |
| Machine guard fence with door | panels 2200 high; posts 60 × 40; mesh 20 × 100 | hinged or sliding door | [Troax guide](https://troax.com/app/uploads/Brochure-Guide-to-better-safe-guarding_EN_2025.pdf) |
| Wall-mounted fire extinguisher | handle at 800–1200 above floor | none (optional pin) | [CWS / ASR A2.2](https://cws-fire-safety.com/en/news/hang-fire-extinguishers-guide) |

Two values still need a reference: the panel widths of the guard fence and the body size of a 6 kg extinguisher. We look these up before building.

### Already in the repo, reuse as is

| Zone | Object | Id |
| --- | --- | --- |
| Storage | Pallet racking bay, 2960 × 1140 × 3000 | #134 |
| Storage | Palletised carton load on Euro pallet | #163 |
| Storage | Mesh pallet box | #141 |
| Storage | Wide-span shelving | #133 |
| Transport | Hand pallet truck | #144 |
| Transport | Roller conveyor with end stop | #166 |
| Production | Six-axis welding robot | #074 |
| Production | MIG/MAG welder on trolley | #072 |
| Production | Mobile fume extractor | #086 |
| Production | Tilt bin rack and small-parts cabinet | #137, #138 |
| Packing | Packing station with tote in-feed | #152 |
| Safety | Fire-resistant safety cabinet | #147 |
| Safety | Drum sump pallet | #149 |
| Access | Mobile platform steps | #146 |

Floor markings, walls, columns and the hall door belong to the environment, not to the object library. They are covered in the layout rules below.

## Layout rules for the environment

The forklift sets the scale of the whole hall: its 3.77 m turning aisle is the widest gap on the floor, and everything else fits around it. Material flows through the site in one direction:

1. **Receiving**: trucks unload pallets at the hall door.
2. **Storage**: pallets go into racking; small parts go to bin racks.
3. **Production**: workbenches, machines and the robot cell turn parts into products.
4. **Packing**: finished goods are packed and palletised.
5. **Shipping**: pallets leave through the same or a second door.

### Distances to respect

| Rule | Value | Source |
| --- | --- | --- |
| Forklift aisle between racks (E25, 1200 mm pallet along forks) | 3.77 m | [Linde datasheet](https://www.linde-mh.com/media/Datasheets/EN_ds_e25_e35_ex_1252_25_en_c_0323_view.pdf) |
| Forklift route edge allowance, per side | 0.50 m; 0.75 m if pedestrians share it | [ASR A1.8](https://umwelt-online.de/recht/arbeitss/arbst.vo/arbst.rl/a1_8.htm) |
| Forklift route passing allowance (two-way) | 0.40 m | [ASR A1.8](https://umwelt-online.de/recht/arbeitss/arbst.vo/arbst.rl/a1_8.htm) |
| Forklift route from doors and stair exits | at least 1.00 m | [ASR A1.8](https://www.forum-verlag.com/fachwissen/arbeitsschutz/asr-a1.8:-gangbreiten-und-laufwege-/) |
| Pedestrian walkway, up to 20 people | 1.00 m (0.90 m up to 5) | [ASR A1.8](https://www.forum-verlag.com/fachwissen/arbeitsschutz/asr-a1.8:-gangbreiten-und-laufwege-/) |
| Aisle between equipment / to a workstation | 1.25 m / 0.60 m | [ASR A1.8](https://www.forum-verlag.com/fachwissen/arbeitsschutz/asr-a1.8:-gangbreiten-und-laufwege-/) |
| Clear height over walkways | at least 2.00 m | [ASR A1.8](https://www.forum-verlag.com/fachwissen/arbeitsschutz/asr-a1.8:-gangbreiten-und-laufwege-/) |
| Service space around a CNC machine | 0.915 m on all sides | [Haas VF-2 layout](https://www.haascnc.com/content/dam/haascnc/pdp_feed/mld/VF-2-2SS-2TR_MLD_11_2021.pdf) |
| Rack frame depth for 1200 mm deep pallets | 1100 mm | [SSI Schäfer](https://www.ssi-schaefer.com/resource/blob/1237198/95480ac95cf399ed954157e412ea42c6/pallet-racking-systems-dam-download-en-15750--data.pdf) |
| Rack beam length for 3 Euro pallets | 2700 mm (3 × 800 + 4 gaps of 75) | [SSI Schäfer](https://www.ssi-schaefer.com/resource/blob/1237198/95480ac95cf399ed954157e412ea42c6/pallet-racking-systems-dam-download-en-15750--data.pdf), [Mecalux](https://www.mecalux.com/warehouse-manual/warehouse-design/forklift-aisle-width) |
| Gap between back-to-back pallets | at least 100 mm | [SSI Schäfer](https://www.ssi-schaefer.com/resource/blob/1237198/95480ac95cf399ed954157e412ea42c6/pallet-racking-systems-dam-download-en-15750--data.pdf) |
| Guard fence 2200 mm high, hazard at 2200 mm | fence at least 400 mm from the hazard | [Troax / ISO 13857](https://troax.com/app/uploads/Brochure-Guide-to-better-safe-guarding_EN_2025.pdf) |
| Workbench height, light / heavy work | 870–1170 / 720–1120 mm | [MSD Prevention / ISO 14738](https://www.msdprevention.com/resource-library/standing-workstation-height-manual-tasks) |
| Fire extinguisher | handle 0.8–1.2 m high; no more than 20 m walk to one | [CWS / ASR A2.2](https://cws-fire-safety.com/en/news/hang-fire-extinguishers-guide) |

### Worked example: sizing a forklift route

ASR A1.8 builds a route width from the vehicle width plus safety allowances. For our 1179 mm wide forklift:

- **One-way, vehicles only:** 1.18 + 2 × 0.50 = **2.18 m**
- **One-way, shared with pedestrians:** 1.18 + 2 × 0.75 = **2.68 m**
- **Two-way, vehicles only:** 2 × 1.18 + 2 × 0.50 + 0.40 = **3.76 m**

Inside the racking the datasheet's 3.77 m turning aisle wins, because the truck must turn 90° to pick a pallet. Doing these sums yourself is the best way to learn the rules.

### Floor markings

Lines are at least 50 mm wide, and 75–100 mm is common on forklift routes. Yellow or white marks traffic routes, yellow-black stripes at 45° mark fixed hazards, red-white marks keep-clear zones, and green marks escape routes ([boxic24 guide](https://boxic24.com/english/ratgeber/floor-marking-guide)).

Two values come from summaries and should be checked against the original standard: the rack clearances (the Mecalux table is partly garbled) and the ISO 13857 mesh distances.

## Glossary and teaching notes

| Term | Meaning |
| --- | --- |
| Typology reference | A real product we use only for the kind of object and its size, never its look or brand. |
| URDF | A text file (XML) that lists an object's parts (links) and how they move (joints). Robots and simulators load it. |
| Link | One rigid part of an object, such as a drawer or a door. Each link gets its own mesh file. |
| Joint | The connection between two links. *Revolute* turns like a hinge, *prismatic* slides like a drawer, *fixed* does not move. |
| Interaction frame | A named point on an object where a robot should act, such as a drawer handle (grasp) or a worktop (place surface). |
| GLB | A compact 3D file format for one mesh with its materials. |
| Environment | A whole scene: the room plus objects placed in it, described by `scene.json`. |
| ASR | German workplace rules (Technische Regeln für Arbeitsstätten). They turn the law into concrete numbers. |
| VDI 2198 | The standard layout of a forklift datasheet, so every brand lists the same dimensions. |
| Ast | "Arbeitsgangbreite": the aisle width a forklift needs to turn and pick a pallet. |
| CC0 | A licence that gives an asset away with no conditions. The only kind we can freely ship. |

**How to read a reference, step by step.** Take the workbench. The kaiserkraft page says 1500 × 750 × 840 mm, a 40 mm top, two 100 mm drawers and one door. That gives us the outer box (1.5 × 0.75 × 0.84 m), three moving parts (two prismatic drawers, one revolute door) and two interaction frames we will want (drawer handles, worktop). We never take its colour, logo or exact frame profile. Try the same exercise on the pillar drill before we build it.

## Next steps and open questions

The suggested build order starts with the objects that are small, common and needed by everything else:

- [x] Euro pallet, empty

  Built as #186 in [PR 1](https://github.com/HaneeshMekala/semantic_digital_twin_meshes/pull/1): 11 boards and 9 blocks at the published sizes, open fork pockets on all four sides.
- [x] Workbench with drawers and cupboard (#187, built together: frame and cupboard by Claude, drawers and slide rails by Yaharu; tutorial in docs/tutorials/build-a-drawer.md)
- [x] Pallet rack bay, three levels

  Built as #188 from the pallet-rack catalogue's 1,100 mm-deep bay table: 2,700 mm clear bay, 3,600 mm frames, beams at 1,600 and 3,100 mm, nine Euro pallet positions as place\_surface frames. Its open render puts a #163 Palletised Carton Load on every position: the first time two of our models are combined.
- [ ] Floor-standing pillar drill
- [ ] Machine guard fence with door
- [ ] Wall-mounted fire extinguisher
- [ ] Counterbalance forklift
- [ ] Vertical CNC machining centre
- [ ] Assemble the production site environment

Open questions:

- Which objects should we build first? The order above is a suggestion.
- How big is the hall? A 30 × 20 m hall fits one rack row, one forklift aisle, four workbenches, two machines and a robot cell; we need a real hall reference.
- Does the site follow German rules (ASR), or another country's?
- The two-way forklift route sum uses two vehicle widths; confirm this against ASR A1.8 Table 3 before we lay out the floor.
