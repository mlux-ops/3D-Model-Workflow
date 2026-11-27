# R18 Architectural Coverage Audit R01

- Scene: 01 | Phase1 Nov25 - R18 extended adjacent context
- Revision: BL-R18-CTX-R06
- Objects: 1201 ({'MESH': 1140, 'CAMERA': 36, 'LIGHT': 18, 'EMPTY': 7})
- Materials: 312
- Packed images: 29; external libraries: 0; unlinked objects: 0

## Floor-by-floor inventory

| Level | Total objects | Walls/openings | Slabs/finishes | Cabinetry/fixtures | CAD evidence |
|---|---:|---:|---:|---:|---:|
| LL | 87 | 71 | 2 | 12 | 2 |
| 1F | 98 | 57 | 3 | 36 | 2 |
| 2F | 119 | 80 | 4 | 33 | 2 |
| RF | 11 | 3 | 4 | 3 | 1 |

## Wall/opening extents (world-space bounding boxes)

- LL: {"min_m": [4.792980194091797, 1.1370563507080078, -1.5748000144958496], "max_m": [19.72844886779785, 8.895994186401367, 1.625599980354309], "size_ft": [49.00088147541356, 25.45583279426955, 10.499999983104194]}
- 1F: {"min_m": [3.840480089187622, 1.1370055675506592, 1.625599980354309], "max_m": [18.858230590820312, 8.895994186401367, 4.521200180053711], "size_ft": [49.27083497910987, 25.455999405678174, 9.500000655181763]}
- 2F: {"min_m": [3.840480089187622, 1.137055516242981, 4.826000213623047], "max_m": [18.83917999267578, 8.895994186401367, 7.5850749015808105], "size_ft": [49.20833301669343, 25.4558355320157, 9.052082309572715]}
- RF: {"min_m": [3.840480089187622, 1.1179555654525757, 8.026399612426758], "max_m": [18.858230590820312, 8.915044784545898, 11.106149673461914], "size_ft": [49.27083497910987, 25.58100137497809, 10.104166866913241]}

## Principal wall/opening objects

### LL
- P1_LL | wall assemblies - CAD profile | size_ft=[49.001, 25.206, 10.5] | props={"source_basis": "DXF CUT hatch contours; schematic closure of framing voids under 4in; original CUT reference retained"}
- W216 | sill wall | size_ft=[1.042, 3.175, 5.833] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W216 | head wall | size_ft=[1.042, 3.175, 2.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W216 | jamb L | size_ft=[0.271, 0.133, 2.667] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W216"}
- W216 | jamb R | size_ft=[0.271, 0.133, 2.667] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W216"}
- W216 | head | size_ft=[0.271, 2.908, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W216"}
- W216 | sill | size_ft=[0.271, 2.908, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W216"}
- W216 | IGU | size_ft=[0.063, 2.908, 2.4] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W216"}
- W217 | sill wall | size_ft=[1.042, 3.175, 5.833] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W217 | head wall | size_ft=[1.042, 3.175, 2.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W217 | jamb L | size_ft=[0.271, 0.133, 2.667] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W217"}
- W217 | jamb R | size_ft=[0.271, 0.133, 2.667] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W217"}
- W217 | head | size_ft=[0.271, 2.908, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W217"}
- W217 | sill | size_ft=[0.271, 2.908, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W217"}
- W217 | IGU | size_ft=[0.063, 2.908, 2.4] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W217"}
- W218 | sill wall | size_ft=[1.042, 3.175, 5.833] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W218 | head wall | size_ft=[1.042, 3.175, 2.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W218 | jamb L | size_ft=[0.271, 0.133, 2.667] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W218"}
- W218 | jamb R | size_ft=[0.271, 0.133, 2.667] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W218"}
- W218 | head | size_ft=[0.271, 2.908, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W218"}
- W218 | sill | size_ft=[0.271, 2.908, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W218"}
- W218 | IGU | size_ft=[0.063, 2.908, 2.4] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W218"}
- W219 | sill wall | size_ft=[1.042, 3.324, 5.833] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W219 | head wall | size_ft=[1.042, 3.324, 2.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W219 | jamb L | size_ft=[0.271, 0.133, 2.667] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W219"}
- W219 | jamb R | size_ft=[0.271, 0.133, 2.667] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W219"}
- W219 | head | size_ft=[0.271, 3.057, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W219"}
- W219 | sill | size_ft=[0.271, 3.057, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W219"}
- W219 | IGU | size_ft=[0.063, 3.057, 2.4] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W219"}
- WB01 | sill wall | size_ft=[2.913, 1.042, 5.833] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- WB01 | head wall | size_ft=[2.913, 1.042, 1.5] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- WB01 | jamb L | size_ft=[0.133, 0.271, 3.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB01"}
- WB01 | jamb R | size_ft=[0.133, 0.271, 3.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB01"}
- WB01 | head | size_ft=[2.646, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB01"}
- WB01 | sill | size_ft=[2.646, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB01"}
- WB01 | IGU | size_ft=[2.646, 0.063, 2.9] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB01"}
- W214 | sill wall | size_ft=[3.333, 1.042, 5.833] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W214 | head wall | size_ft=[3.333, 1.042, 1.5] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W214 | jamb L | size_ft=[0.133, 0.271, 3.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W214"}
- W214 | jamb R | size_ft=[0.133, 0.271, 3.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W214"}
- W214 | head | size_ft=[3.067, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W214"}
- W214 | sill | size_ft=[3.067, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W214"}
- W214 | IGU | size_ft=[3.067, 0.063, 2.9] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W214"}
- W215 | sill wall | size_ft=[3.036, 1.042, 5.833] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W215 | head wall | size_ft=[3.036, 1.042, 1.5] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W215 | jamb L | size_ft=[0.133, 0.271, 3.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W215"}
- W215 | jamb R | size_ft=[0.133, 0.271, 3.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W215"}
- W215 | head | size_ft=[2.769, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W215"}
- W215 | sill | size_ft=[2.769, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W215"}
- W215 | IGU | size_ft=[2.769, 0.063, 2.9] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W215"}
- WB03 | sill wall | size_ft=[3.115, 1.042, 5.833] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- WB03 | head wall | size_ft=[3.115, 1.042, 1.5] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- WB03 | jamb L | size_ft=[0.133, 0.271, 3.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB03"}
- WB03 | jamb R | size_ft=[0.133, 0.271, 3.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB03"}
- WB03 | head | size_ft=[2.849, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB03"}
- WB03 | sill | size_ft=[2.849, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB03"}
- WB03 | IGU | size_ft=[2.849, 0.063, 2.9] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB03"}
- WB04 | sill wall | size_ft=[3.333, 1.042, 5.833] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- WB04 | head wall | size_ft=[3.333, 1.042, 1.5] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- WB04 | jamb L | size_ft=[0.133, 0.271, 3.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB04"}
- WB04 | jamb R | size_ft=[0.133, 0.271, 3.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB04"}
- WB04 | head | size_ft=[3.067, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB04"}
- WB04 | sill | size_ft=[3.067, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB04"}
- WB04 | IGU | size_ft=[3.067, 0.063, 2.9] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB04"}
- WB02 | sill wall | size_ft=[3.0, 1.042, 5.833] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- WB02 | head wall | size_ft=[3.0, 1.042, 1.667] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- WB02 | jamb L | size_ft=[0.133, 0.271, 3.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB02"}
- WB02 | jamb R | size_ft=[0.133, 0.271, 3.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB02"}
- WB02 | head | size_ft=[2.733, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB02"}
- WB02 | sill | size_ft=[2.733, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB02"}
- WB02 | IGU | size_ft=[2.733, 0.062, 2.733] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB02"}
### 1F
- P1_1F | wall assemblies - CAD profile | size_ft=[49.271, 25.456, 9.5] | props={"source_basis": "DXF CUT hatch contours; schematic closure of framing voids under 4in; original CUT reference retained"}
- W101 | head wall | size_ft=[0.75, 10.56, 1.333] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W101 | jamb L | size_ft=[0.271, 0.133, 8.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W101"}
- W101 | jamb R | size_ft=[0.271, 0.133, 8.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W101"}
- W101 | head | size_ft=[0.271, 10.293, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W101"}
- W101 | sill | size_ft=[0.271, 10.293, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W101"}
- W101 | IGU | size_ft=[0.062, 10.293, 7.9] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W101"}
- W101 | multi-slide meeting stile | size_ft=[0.233, 0.133, 7.9] | props={"source_basis": "A102/A103 multi-slide intent; panel count/profile visual only"}
- W104 | sill wall | size_ft=[0.75, 5.333, 3.375] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W104 | head wall | size_ft=[0.75, 5.333, 1.458] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W104 | jamb L | size_ft=[0.271, 0.133, 4.667] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W104"}
- W104 | jamb R | size_ft=[0.271, 0.133, 4.667] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W104"}
- W104 | head | size_ft=[0.271, 5.067, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W104"}
- W104 | sill | size_ft=[0.271, 5.067, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W104"}
- W104 | IGU | size_ft=[0.063, 5.067, 4.4] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W104"}
- W103 | sill wall | size_ft=[3.093, 0.75, 0.5] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W103 | head wall | size_ft=[3.093, 0.75, 0.833] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W103 | jamb L | size_ft=[0.133, 0.271, 8.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W103"}
- W103 | jamb R | size_ft=[0.133, 0.271, 8.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W103"}
- W103 | head | size_ft=[2.826, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W103"}
- W103 | sill | size_ft=[2.826, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W103"}
- W103 | IGU | size_ft=[2.826, 0.063, 7.9] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W103"}
- W113 | sill wall | size_ft=[2.84, 0.75, 0.5] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W113 | head wall | size_ft=[2.84, 0.75, 0.833] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W113 | jamb L | size_ft=[0.133, 0.271, 8.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W113"}
- W113 | jamb R | size_ft=[0.133, 0.271, 8.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W113"}
- W113 | head | size_ft=[2.573, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W113"}
- W113 | sill | size_ft=[2.573, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W113"}
- W113 | IGU | size_ft=[2.573, 0.063, 7.9] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W113"}
- W107 | sill wall | size_ft=[3.0, 0.75, 0.5] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W107 | head wall | size_ft=[3.0, 0.75, 0.833] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W107 | jamb L | size_ft=[0.133, 0.271, 8.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W107"}
- W107 | jamb R | size_ft=[0.133, 0.271, 8.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W107"}
- W107 | head | size_ft=[2.733, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W107"}
- W107 | sill | size_ft=[2.733, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W107"}
- W107 | IGU | size_ft=[2.733, 0.063, 7.9] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W107"}
- W114 | sill wall | size_ft=[2.0, 0.75, 0.5] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W114 | head wall | size_ft=[2.0, 0.75, 0.833] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W114 | jamb L | size_ft=[0.133, 0.271, 8.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W114"}
- W114 | jamb R | size_ft=[0.133, 0.271, 8.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W114"}
- W114 | head | size_ft=[1.733, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W114"}
- W114 | sill | size_ft=[1.733, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W114"}
- W114 | IGU | size_ft=[1.733, 0.063, 7.9] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W114"}
- W108 | head wall | size_ft=[8.399, 0.75, 1.333] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W108 | jamb L | size_ft=[0.133, 0.271, 8.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W108"}
- W108 | jamb R | size_ft=[0.133, 0.271, 8.167] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W108"}
- W108 | head | size_ft=[8.132, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W108"}
- W108 | sill | size_ft=[8.132, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W108"}
- W108 | IGU | size_ft=[8.132, 0.063, 7.9] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W108"}
- W108 | multi-slide meeting stile | size_ft=[0.133, 0.233, 7.9] | props={"source_basis": "A102/A103 multi-slide intent; panel count/profile visual only"}
- W106 | sill wall | size_ft=[3.21, 0.75, 3.354] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W106 | head wall | size_ft=[3.21, 0.75, 3.146] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W106 | jamb L | size_ft=[0.133, 0.271, 3.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W106"}
- W106 | jamb R | size_ft=[0.133, 0.271, 3.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W106"}
- W106 | head | size_ft=[2.944, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W106"}
- W106 | sill | size_ft=[2.944, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W106"}
- W106 | IGU | size_ft=[2.944, 0.063, 2.733] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W106"}
### 2F
- P1_2F | wall assemblies - CAD profile | size_ft=[49.208, 25.456, 9.052] | props={"source_basis": "DXF CUT hatch contours; schematic closure of framing voids under 4in; original CUT reference retained"}
- W201 | sill wall | size_ft=[0.75, 2.461, 3.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W201 | jamb L | size_ft=[0.271, 0.133, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W201"}
- W201 | jamb R | size_ft=[0.271, 0.133, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W201"}
- W201 | head | size_ft=[0.271, 2.194, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W201"}
- W201 | sill | size_ft=[0.271, 2.194, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W201"}
- W201 | IGU | size_ft=[0.062, 2.194, 5.733] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W201"}
- W211 | sill wall | size_ft=[0.75, 2.381, 3.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W211 | jamb L | size_ft=[0.271, 0.133, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W211"}
- W211 | jamb R | size_ft=[0.271, 0.133, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W211"}
- W211 | head | size_ft=[0.271, 2.115, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W211"}
- W211 | sill | size_ft=[0.271, 2.115, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W211"}
- W211 | IGU | size_ft=[0.062, 2.115, 5.733] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W211"}
- W212 | sill wall | size_ft=[0.75, 2.302, 3.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W212 | jamb L | size_ft=[0.271, 0.133, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W212"}
- W212 | jamb R | size_ft=[0.271, 0.133, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W212"}
- W212 | head | size_ft=[0.271, 2.035, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W212"}
- W212 | sill | size_ft=[0.271, 2.035, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W212"}
- W212 | IGU | size_ft=[0.062, 2.035, 5.733] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W212"}
- W213 | sill wall | size_ft=[0.75, 3.175, 3.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W213 | jamb L | size_ft=[0.271, 0.133, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W213"}
- W213 | jamb R | size_ft=[0.271, 0.133, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W213"}
- W213 | head | size_ft=[0.271, 2.908, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W213"}
- W213 | sill | size_ft=[0.271, 2.908, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W213"}
- W213 | IGU | size_ft=[0.062, 2.908, 5.733] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W213"}
- W203 | jamb L | size_ft=[0.271, 0.133, 9.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W203"}
- W203 | jamb R | size_ft=[0.271, 0.133, 9.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W203"}
- W203 | head | size_ft=[0.271, 5.01, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W203"}
- W203 | sill | size_ft=[0.271, 5.01, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W203"}
- W203 | IGU | size_ft=[0.063, 5.01, 8.785] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W203"}
- W202 | sill wall | size_ft=[2.712, 0.75, 3.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W202 | jamb L | size_ft=[0.133, 0.271, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W202"}
- W202 | jamb R | size_ft=[0.133, 0.271, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W202"}
- W202 | head | size_ft=[2.446, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W202"}
- W202 | sill | size_ft=[2.446, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W202"}
- W202 | IGU | size_ft=[2.446, 0.063, 5.733] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W202"}
- W204 | sill wall | size_ft=[3.204, 0.75, 3.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W204 | jamb L | size_ft=[0.133, 0.271, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W204"}
- W204 | jamb R | size_ft=[0.133, 0.271, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W204"}
- W204 | head | size_ft=[2.938, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W204"}
- W204 | sill | size_ft=[2.938, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W204"}
- W204 | IGU | size_ft=[2.938, 0.063, 5.733] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W204"}
- W205 | sill wall | size_ft=[7.331, 0.75, 3.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W205 | jamb L | size_ft=[0.133, 0.271, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W205"}
- W205 | jamb R | size_ft=[0.133, 0.271, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W205"}
- W205 | head | size_ft=[7.064, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W205"}
- W205 | sill | size_ft=[7.064, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W205"}
- W205 | IGU | size_ft=[7.064, 0.063, 5.733] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W205"}
- W206 | sill wall | size_ft=[4.833, 0.75, 3.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W206 | jamb L | size_ft=[0.133, 0.271, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W206"}
- W206 | jamb R | size_ft=[0.133, 0.271, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W206"}
- W206 | head | size_ft=[4.567, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W206"}
- W206 | sill | size_ft=[4.567, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W206"}
- W206 | IGU | size_ft=[4.567, 0.063, 5.733] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W206"}
- W207 | jamb L | size_ft=[0.133, 0.271, 9.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W207"}
- W207 | jamb R | size_ft=[0.133, 0.271, 9.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W207"}
- W207 | head | size_ft=[5.822, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W207"}
- W207 | sill | size_ft=[5.822, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W207"}
- W207 | IGU | size_ft=[5.822, 0.063, 8.785] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W207"}
- W207 | multi-slide meeting stile | size_ft=[0.133, 0.233, 8.785] | props={"source_basis": "A102/A103 multi-slide intent; panel count/profile visual only"}
- W210 | sill wall | size_ft=[2.667, 0.75, 3.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W210 | jamb L | size_ft=[0.133, 0.271, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W210"}
- W210 | jamb R | size_ft=[0.133, 0.271, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W210"}
- W210 | head | size_ft=[2.4, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W210"}
- W210 | sill | size_ft=[2.4, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W210"}
- W210 | IGU | size_ft=[2.4, 0.063, 5.733] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W210"}
- W209 | sill wall | size_ft=[0.75, 7.865, 3.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W209 | jamb L | size_ft=[0.271, 0.133, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W209"}
- W209 | jamb R | size_ft=[0.271, 0.133, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W209"}
- W209 | head | size_ft=[0.271, 7.598, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W209"}
- W209 | sill | size_ft=[0.271, 7.598, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W209"}
- W209 | IGU | size_ft=[0.063, 7.598, 5.733] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W209"}
- W208 | sill wall | size_ft=[5.0, 0.75, 3.052] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W208 | jamb L | size_ft=[0.133, 0.271, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W208"}
- W208 | jamb R | size_ft=[0.133, 0.271, 6.0] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W208"}
- W208 | head | size_ft=[4.733, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W208"}
- W208 | sill | size_ft=[4.733, 0.271, 0.133] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W208"}
- W208 | IGU | size_ft=[4.733, 0.063, 5.733] | props={"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W208"}
- R05 | W203 fall protection study | size_ft=[0.032, 5.143, 3.5] | props={"source_basis": "A103 explicit guard / opening limiter hold. 42in visual study; no attachment, rail engineering or approved type.", "coordination_status": "Guard design and window operation held; not code certification."}
- R05 | W207 fall protection study | size_ft=[5.955, 0.032, 3.5] | props={"source_basis": "A103 explicit guard / opening limiter hold. 42in visual study; no attachment, rail engineering or approved type.", "coordination_status": "Guard design and window operation held; not code certification."}
### RF
- A104 | parapet cut profile | size_ft=[49.271, 25.581, 5.0] | props={"source_basis": "A104 hatch A2; parapet top 31ft4in; metal coping/overflow details held"}
- A104 | doghouse walls - 198.107SF envelope | size_ft=[15.453, 12.82, 9.167] | props={"source_basis": "A104 hatches 4FC/890; exact CAD enclosure bounds; roof-deck access opening held"}
- A104 | mechanical partition | size_ft=[3.437, 7.65, 9.167] | props={"source_basis": "A104 hatches 525/527/529, mechanical room configuration; louvered door details held"}

## Door/window-related object candidates

- W216 | jamb L | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W216"}
- W216 | jamb R | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W216"}
- W216 | head | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W216"}
- W216 | sill | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W216"}
- W216 | IGU | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W216"}
- W217 | jamb L | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W217"}
- W217 | jamb R | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W217"}
- W217 | head | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W217"}
- W217 | sill | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W217"}
- W217 | IGU | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W217"}
- W218 | jamb L | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W218"}
- W218 | jamb R | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W218"}
- W218 | head | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W218"}
- W218 | sill | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W218"}
- W218 | IGU | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W218"}
- W219 | jamb L | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W219"}
- W219 | jamb R | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W219"}
- W219 | head | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W219"}
- W219 | sill | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W219"}
- W219 | IGU | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W219"}
- WB01 | jamb L | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB01"}
- WB01 | jamb R | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB01"}
- WB01 | head | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB01"}
- WB01 | sill | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB01"}
- WB01 | IGU | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB01"}
- W214 | jamb L | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W214"}
- W214 | jamb R | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W214"}
- W214 | head | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W214"}
- W214 | sill | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W214"}
- W214 | IGU | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W214"}
- W215 | jamb L | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W215"}
- W215 | jamb R | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W215"}
- W215 | head | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W215"}
- W215 | sill | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W215"}
- W215 | IGU | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W215"}
- WB03 | jamb L | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB03"}
- WB03 | jamb R | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB03"}
- WB03 | head | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB03"}
- WB03 | sill | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB03"}
- WB03 | IGU | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB03"}
- WB04 | jamb L | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB04"}
- WB04 | jamb R | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB04"}
- WB04 | head | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB04"}
- WB04 | sill | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB04"}
- WB04 | IGU | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB04"}
- WB02 | jamb L | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB02"}
- WB02 | jamb R | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB02"}
- WB02 | head | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB02"}
- WB02 | sill | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB02"}
- WB02 | IGU | ['Walls and openings | P1_LL'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "WB02"}
- W101 | jamb L | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W101"}
- W101 | jamb R | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W101"}
- W101 | head | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W101"}
- W101 | sill | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W101"}
- W101 | IGU | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W101"}
- W104 | jamb L | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W104"}
- W104 | jamb R | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W104"}
- W104 | head | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W104"}
- W104 | sill | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W104"}
- W104 | IGU | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W104"}
- W103 | jamb L | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W103"}
- W103 | jamb R | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W103"}
- W103 | head | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W103"}
- W103 | sill | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W103"}
- W103 | IGU | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W103"}
- W113 | jamb L | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W113"}
- W113 | jamb R | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W113"}
- W113 | head | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W113"}
- W113 | sill | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W113"}
- W113 | IGU | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W113"}
- W107 | jamb L | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W107"}
- W107 | jamb R | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W107"}
- W107 | head | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W107"}
- W107 | sill | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W107"}
- W107 | IGU | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W107"}
- W114 | jamb L | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W114"}
- W114 | jamb R | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W114"}
- W114 | head | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W114"}
- W114 | sill | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W114"}
- W114 | IGU | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W114"}
- W108 | jamb L | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W108"}
- W108 | jamb R | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W108"}
- W108 | head | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W108"}
- W108 | sill | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W108"}
- W108 | IGU | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W108"}
- W106 | jamb L | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W106"}
- W106 | jamb R | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W106"}
- W106 | head | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W106"}
- W106 | sill | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W106"}
- W106 | IGU | ['Walls and openings | P1_1F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W106"}
- W201 | sill wall | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W201 | jamb L | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W201"}
- W201 | jamb R | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W201"}
- W201 | head | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W201"}
- W201 | sill | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W201"}
- W201 | IGU | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W201"}
- W211 | jamb L | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W211"}
- W211 | jamb R | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W211"}
- W211 | head | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W211"}
- W211 | sill | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W211"}
- W211 | IGU | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W211"}
- W212 | jamb L | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W212"}
- W212 | jamb R | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W212"}
- W212 | head | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W212"}
- W212 | sill | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W212"}
- W212 | IGU | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W212"}
- W213 | jamb L | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W213"}
- W213 | jamb R | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W213"}
- W213 | head | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W213"}
- W213 | sill | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W213"}
- W213 | IGU | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W213"}
- W203 | jamb L | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W203"}
- W203 | jamb R | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W203"}
- W203 | head | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W203"}
- W203 | sill | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W203"}
- W203 | IGU | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W203"}
- W202 | sill wall | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W202 | jamb L | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W202"}
- W202 | jamb R | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W202"}
- W202 | head | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W202"}
- W202 | sill | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W202"}
- W202 | IGU | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W202"}
- W204 | sill wall | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W204 | jamb L | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W204"}
- W204 | jamb R | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W204"}
- W204 | head | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W204"}
- W204 | sill | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W204"}
- W204 | IGU | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W204"}
- W205 | sill wall | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W205 | jamb L | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W205"}
- W205 | jamb R | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W205"}
- W205 | head | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W205"}
- W205 | sill | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W205"}
- W205 | IGU | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W205"}
- W206 | sill wall | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held"}
- W206 | jamb L | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W206"}
- W206 | jamb R | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W206"}
- W206 | head | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W206"}
- W206 | sill | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W206"}
- W206 | IGU | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W206"}
- W207 | jamb L | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W207"}
- W207 | jamb R | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W207"}
- W207 | head | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W207"}
- W207 | sill | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W207"}
- W207 | IGU | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W207"}
- W207 | multi-slide meeting stile | ['Walls and openings | P1_2F'] | {"source_basis": "A102/A103 multi-slide intent; panel count/profile visual only"}
- W210 | jamb L | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W210"}
- W210 | jamb R | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W210"}
- W210 | head | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W210"}
- W210 | sill | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W210"}
- W210 | IGU | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W210"}
- W209 | jamb L | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W209"}
- W209 | jamb R | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W209"}
- W209 | head | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W209"}
- W209 | sill | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W209"}
- W209 | IGU | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W209"}
- W208 | jamb L | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W208"}
- W208 | jamb R | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W208"}
- W208 | head | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W208"}
- W208 | sill | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W208"}
- W208 | IGU | ['Walls and openings | P1_2F'] | {"source_basis": "A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held; visual frame profile, operation and exact product held", "window_mark": "W208"}
- R05 | W203 fall protection study | ['Walls and openings | P1_2F'] | {"source_basis": "A103 explicit guard / opening limiter hold. 42in visual study; no attachment, rail engineering or approved type.", "coordination_status": "Guard design and window operation held; not code certification."}
- R05 | W207 fall protection study | ['Walls and openings | P1_2F'] | {"source_basis": "A103 explicit guard / opening limiter hold. 42in visual study; no attachment, rail engineering or approved type.", "coordination_status": "Guard design and window operation held; not code certification."}
- R11 | C05 W206 mirror envelope 1 - HOLD | ['R11 | Coordination witnesses - NOT installation'] | {"coordination_status": "MR-01 24x36 nominal at basin center; no verified mounting. {\"index\": 1, \"center\": [472.761, 63.186], \"mirror_x_in\": [460.761, 484.761], \"glazing_overlap_in\": 0, \"nearest_gap_in\": 0.8799999999999955, \"mirror_aff_in\": [43.2, 79.2]}"}
- R11 | C05 W206 mirror envelope 2 - HOLD | ['R11 | Coordination witnesses - NOT installation'] | {"coordination_status": "MR-01 24x36 nominal at basin center; no verified mounting. {\"index\": 2, \"center\": [549.8795, 63.186], \"mirror_x_in\": [537.8795, 561.8795], \"glazing_overlap_in\": 5.761499999999955, \"nearest_gap_in\": 0, \"mirror_aff_in\": [43.2, 79.2]}"}

## Window group sizes

| Mark | Parts | Overall X/Y/Z size (in) |
|---|---:|---|
| W101 | 5 | [3.25, 126.72, 98.0] |
| W103 | 5 | [37.111, 3.25, 98.0] |
| W104 | 5 | [3.25, 64.0, 56.0] |
| W106 | 5 | [38.524, 3.25, 36.0] |
| W107 | 5 | [36.0, 3.25, 98.0] |
| W108 | 5 | [100.786, 3.25, 98.0] |
| W113 | 5 | [34.081, 3.25, 98.0] |
| W114 | 5 | [24.0, 3.25, 98.0] |
| W201 | 5 | [3.25, 29.527, 72.0] |
| W202 | 5 | [32.547, 3.25, 72.0] |
| W203 | 5 | [3.25, 63.32, 108.625] |
| W204 | 5 | [38.451, 3.25, 72.0] |
| W205 | 5 | [87.974, 3.25, 72.0] |
| W206 | 5 | [58.0, 3.25, 72.0] |
| W207 | 5 | [73.064, 3.25, 108.625] |
| W208 | 5 | [60.0, 3.25, 72.0] |
| W209 | 5 | [3.25, 94.38, 72.0] |
| W210 | 5 | [32.0, 3.25, 72.0] |
| W211 | 5 | [3.25, 28.575, 72.0] |
| W212 | 5 | [3.25, 27.622, 72.0] |
| W213 | 5 | [3.25, 38.1, 72.0] |
| W214 | 5 | [40.0, 3.25, 38.0] |
| W215 | 5 | [36.433, 3.25, 38.0] |
| W216 | 5 | [3.25, 38.1, 32.0] |
| W217 | 5 | [3.25, 38.1, 32.0] |
| W218 | 5 | [3.25, 38.1, 32.0] |
| W219 | 5 | [3.25, 39.89, 32.0] |
| WB01 | 5 | [34.955, 3.25, 38.0] |
| WB02 | 5 | [36.0, 3.25, 36.0] |
| WB03 | 5 | [37.383, 3.25, 38.0] |
| WB04 | 5 | [40.0, 3.25, 38.0] |

## Named door objects

- R07 | H3 Outside paver at bifold | ['R07 | H3/H5 roof threshold - unresolved'] | [0.0, 0.0, 0.0] | {"source_basis": "A104 H3 exact spot elevations", "elevation_inches": 330.3125, "status": "Coordination datum only; no verified opening"}
- R14 CTX garage door study 566354 | ['07 | Interpreted near facade details - NOT surveyed'] | [0.035, 12.36, 7.12] | {"basis": "Approximate alley-facing door study based on accessory footprint; exact opening unavailable"}
- R14 CTX garage door study 566743 | ['07 | Interpreted near facade details - NOT surveyed'] | [0.263, 12.358, 6.353] | {"basis": "Approximate alley-facing door study based on accessory footprint; exact opening unavailable"}
- R14 CTX garage door study 566758 | ['07 | Interpreted near facade details - NOT surveyed'] | [0.39, 10.097, 7.12] | {"basis": "Approximate alley-facing door study based on accessory footprint; exact opening unavailable"}
- R14 CTX garage door study 566776 | ['07 | Interpreted near facade details - NOT surveyed'] | [0.054, 10.313, 7.12] | {"basis": "Approximate alley-facing door study based on accessory footprint; exact opening unavailable"}
- R14 CTX garage door study 566787 | ['07 | Interpreted near facade details - NOT surveyed'] | [0.129, 12.36, 7.12] | {"basis": "Approximate alley-facing door study based on accessory footprint; exact opening unavailable"}
- R14 CTX garage door study 566799 | ['07 | Interpreted near facade details - NOT surveyed'] | [0.149, 8.653, 6.653] | {"basis": "Approximate alley-facing door study based on accessory footprint; exact opening unavailable"}

## Stair/circulation-related object candidates

- P1_1F | finished slab and underside | ['Slabs and finishes | P1_1F'] | {"source_basis": "A102 CAD line 148 + S-101 21E/224/2A1 (Nov23), extend existing void to inner wall at x732.7; R11 removes only remaining 552.74472 sq in.", "coordination_status": "Source-supported opening geometry; framing, landing, guard, headroom and actual threshold remain held."}
- R05 | W203 fall protection study | ['Walls and openings | P1_2F'] | {"source_basis": "A103 explicit guard / opening limiter hold. 42in visual study; no attachment, rail engineering or approved type.", "coordination_status": "Guard design and window operation held; not code certification."}
- R05 | W207 fall protection study | ['Walls and openings | P1_2F'] | {"source_basis": "A103 explicit guard / opening limiter hold. 42in visual study; no attachment, rail engineering or approved type.", "coordination_status": "Guard design and window operation held; not code certification."}
- A104 | enclosure floor - stair void | ['Slabs and finishes | P1_RF'] | {"source_basis": "A104 enclosure footprint minus D-shaped source stair opening; threshold coordination hold", "coordination_status": "H3 paver 330.3125in versus floor327.25in: 3.0625in step, floor raise vs threshold detail owner/A decision. No unapproved opening or alteration to 18R flight."}
- LL to 1F | tread 01 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 01 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | tread 02 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 02 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | tread 03 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 03 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | tread 04 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 04 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | tread 05 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 05 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | tread 06 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 06 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | tread 07 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 07 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | tread 08 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 08 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | tread 09 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 09 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | tread 10 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 10 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | tread 11 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 11 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | tread 12 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 12 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | tread 13 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 13 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | tread 14 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 14 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | tread 15 | ['LL to 1F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- LL to 1F | riser 15 | ['LL to 1F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- LL to 1F | inner guard study 01 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- LL to 1F | inner guard study 02 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- LL to 1F | inner guard study 03 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- LL to 1F | inner guard study 04 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- LL to 1F | inner guard study 05 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- LL to 1F | inner guard study 06 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- LL to 1F | inner guard study 07 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- LL to 1F | inner guard study 08 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- LL to 1F | inner guard study 09 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- LL to 1F | inner guard study 10 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- LL to 1F | inner guard study 11 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- LL to 1F | inner guard study 12 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- LL to 1F | inner guard study 13 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- LL to 1F | inner guard study 14 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- LL to 1F | inner guard study 15 | ['LL to 1F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | tread 01 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 01 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | tread 02 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 02 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | tread 03 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 03 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | tread 04 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 04 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | tread 05 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 05 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | tread 06 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 06 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | tread 07 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 07 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | tread 08 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 08 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | tread 09 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 09 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | tread 10 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 10 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | tread 11 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 11 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | tread 12 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 12 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | tread 13 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 13 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | tread 14 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 14 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | tread 15 | ['1F to 2F | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 1F to 2F | riser 15 | ['1F to 2F | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 1F to 2F | inner guard study 01 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | inner guard study 02 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | inner guard study 03 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | inner guard study 04 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | inner guard study 05 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | inner guard study 06 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | inner guard study 07 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | inner guard study 08 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | inner guard study 09 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | inner guard study 10 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | inner guard study 11 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | inner guard study 12 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | inner guard study 13 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | inner guard study 14 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 1F to 2F | inner guard study 15 | ['1F to 2F | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | tread 01 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 01 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 02 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 02 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 03 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 03 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 04 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 04 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 05 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 05 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 06 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 06 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 07 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 07 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 08 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 08 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 09 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 09 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 10 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 10 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 11 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 11 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 12 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 12 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 13 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 13 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 14 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 14 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 15 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 15 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 16 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 16 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | tread 17 | ['2F to roof | stair flight'] | {"source_basis": "A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail"}
- 2F to roof | riser 17 | ['2F to roof | stair flight'] | {"source_basis": "Equal-riser schematic face"}
- 2F to roof | inner guard study 01 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 02 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 03 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 04 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 05 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 06 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 07 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 08 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 09 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 10 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 11 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 12 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 13 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 14 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 15 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 16 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- 2F to roof | inner guard study 17 | ['2F to roof | stair flight'] | {"source_basis": "Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held"}
- R07 | Rear stair tread 01 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Equal-rise diagram; structure and nosing held"}
- R07 | Rear stair riser 01 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Riser face schematic, not construction"}
- R07 | Rear stair tread 02 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Equal-rise diagram; structure and nosing held"}
- R07 | Rear stair riser 02 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Riser face schematic, not construction"}
- R07 | Rear stair tread 03 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Equal-rise diagram; structure and nosing held"}
- R07 | Rear stair riser 03 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Riser face schematic, not construction"}
- R07 | Rear stair tread 04 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Equal-rise diagram; structure and nosing held"}
- R07 | Rear stair riser 04 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Riser face schematic, not construction"}
- R07 | Rear stair tread 05 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Equal-rise diagram; structure and nosing held"}
- R07 | Rear stair riser 05 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Riser face schematic, not construction"}
- R07 | Rear stair tread 06 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Equal-rise diagram; structure and nosing held"}
- R07 | Rear stair riser 06 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Riser face schematic, not construction"}
- R07 | Rear stair tread 07 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Equal-rise diagram; structure and nosing held"}
- R07 | Rear stair riser 07 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Riser face schematic, not construction"}
- R07 | Rear stair tread 08 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Equal-rise diagram; structure and nosing held"}
- R07 | Rear stair riser 08 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Riser face schematic, not construction"}
- R07 | Rear stair last riser | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.", "coordination_status": "Grade landing and door operation held"}
- R07 | Rear stair guard study 01 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 D0C requires guards; 36in nominal visualization", "coordination_status": "Not approved guard engineering; stair opening, landing and attachments held"}
- R07 | Rear stair guard study 02 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 D0C requires guards; 36in nominal visualization", "coordination_status": "Not approved guard engineering; stair opening, landing and attachments held"}
- R07 | Rear stair guard study 03 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 D0C requires guards; 36in nominal visualization", "coordination_status": "Not approved guard engineering; stair opening, landing and attachments held"}
- R07 | Rear stair guard study 04 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 D0C requires guards; 36in nominal visualization", "coordination_status": "Not approved guard engineering; stair opening, landing and attachments held"}
- R07 | Rear stair guard study 05 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 D0C requires guards; 36in nominal visualization", "coordination_status": "Not approved guard engineering; stair opening, landing and attachments held"}
- R07 | Rear stair guard study 06 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 D0C requires guards; 36in nominal visualization", "coordination_status": "Not approved guard engineering; stair opening, landing and attachments held"}
- R07 | Rear stair guard study 07 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 D0C requires guards; 36in nominal visualization", "coordination_status": "Not approved guard engineering; stair opening, landing and attachments held"}
- R07 | Rear stair guard study 08 | ['R07 | Rear stair A102 - 9R grade flight'] | {"source_basis": "A102 D0C requires guards; 36in nominal visualization", "coordination_status": "Not approved guard engineering; stair opening, landing and attachments held"}
- 04 | Helix from first floor hall | ['07 | Inspection cameras and lights'] | {}
- Stair fill | ['07 | Inspection cameras and lights'] | {"purpose": "Temporary visualization lighting, not electrical design"}
- 20 | Rear stair coordination | ['07 | Inspection cameras and lights'] | {}
- R11 | C02 drawn landing 31.744in - HOLD | ['R11 | Coordination witnesses - NOT installation'] | {"coordination_status": "Measured CAD midwidth clear distance, not approved. Source note 36in, reconcile datum; no wall moved."}
- R17 | 2304 W CULLOM AVE | porch columns, railings and stair study | ['16 | R17 address photo-based facade refinements'] | {"evidence": "Address-matched exterior listing photograph. 2306: dark brick house, prominent front porch with white painted posts/railings, front-facing gable and small attic opening. 2304: pale siding, front porch and gable. Porch section, dimensions, post count and stair rise interpreted from perspective; not survey measured."}
- R17 | 2306 W CULLOM AVE | porch columns, railings and stair study | ['16 | R17 address photo-based facade refinements'] | {"evidence": "Address-matched exterior listing photograph. 2306: dark brick house, prominent front porch with white painted posts/railings, front-facing gable and small attic opening. 2304: pale siding, front porch and gable. Porch section, dimensions, post count and stair rise interpreted from perspective; not survey measured."}

## Roof objects

- A104 | parapet cut profile | [49.271, 25.581, 5.0] | {"source_basis": "A104 hatch A2; parapet top 31ft4in; metal coping/overflow details held"}
- A104 | doghouse walls - 198.107SF envelope | [15.453, 12.82, 9.167] | {"source_basis": "A104 hatches 4FC/890; exact CAD enclosure bounds; roof-deck access opening held"}
- A104 | mechanical partition | [3.437, 7.65, 9.167] | {"source_basis": "A104 hatches 525/527/529, mechanical room configuration; louvered door details held"}
- A104 | roof deck slope 1 | [49.271, 12.791, 2.651] | {"source_basis": "A104 explicit roof eave/ridge walking heights, provisional total roof zone; no truss design"}
- A104 | roof deck slope 2 | [49.271, 12.791, 2.651] | {"source_basis": "A104 explicit roof eave/ridge walking heights, provisional total roof zone; no truss design"}
- A104 | enclosure floor - stair void | [15.453, 12.82, 0.833] | {"source_basis": "A104 enclosure footprint minus D-shaped source stair opening; threshold coordination hold", "coordination_status": "H3 paver 330.3125in versus floor327.25in: 3.0625in step, floor raise vs threshold detail owner/A decision. No unapproved opening or alteration to 18R flight."}
- A104 | enclosure roof | [15.453, 12.82, 0.833] | {"source_basis": "A104 doghouse roof top +37ft3.25in, assembly depth diagrammatic"}
- A104 | condenser screen | [8.725, 6.48, 2.714] | {"source_basis": "A104 hatch138/13A, top per 36in screen note; louvers and equipment clearances held"}
- A104 | ACCU 1 - dimension envelope, not product | [3.0, 3.0, 2.5] | {"source_basis": "A104 130/134 footprint; <=30in height limit, 4in rails; actual equipment TBD", "coordination_status": "Equipment envelope only; MEP clearance and model selection held"}
- A104 | ACCU 2 - dimension envelope, not product | [3.0, 3.0, 2.5] | {"source_basis": "A104 130/134 footprint; <=30in height limit, 4in rails; actual equipment TBD", "coordination_status": "Equipment envelope only; MEP clearance and model selection held"}
- A104 | DXF linework witness | [49.379, 26.464, 0.0] | {}

## Context collection groups

- 10 | Neighborhood context CTX-R01 - GIS and interpreted detail (0 objects)

## Camera inventory

- 01 | Phase1 exterior corner
- 02 | Roof enclosure and parapet
- 03 | Kitchen / island
- 04 | Helix from first floor hall
- 05 | Living and gallery
- 06 | Primary bath and exact Kohler
- 07 | Bath2 double vanity
- 08 | Lower level spa vanity
- 09 | Lower level circulation
- 10 | First floor axonometric
- 11 | Second floor axonometric
- 12 | Lower level axonometric
- 13 | Primary bedroom CAD coordination
- 14 | Powder CAD coordination
- 15 | Primary vanity exact Kohler
- 16 | Primary WC nominal proxy
- 17 | Bedroom 1
- 18 | Bedroom 2
- 19 | Bedroom 3
- 20 | Rear stair coordination
- 21 | Primary shower plan geometry
- 22 | Native dining assembly
- 23 | Kitchen faucet reach study
- CTX | 01 Cullom street
- CTX | 02 Cullom Oakley corner
- CTX | 03 Oakley frontage
- CTX | 04 neighborhood aerial
- CTX | 05 rear alley relationship
- CTX | 06 full 660ft context
- R14 CTX | 07 rooftop relationship
- R14 CTX | 08 rear elevated context
- R15 CTX | 09 rooftop outward
- R16 CTX | 10 sidewalk and curb transition
- R17 CTX | 11 Cullom neighboring photo elevations
- R18 CTX | 12A 2301-2303 W Cullom street facade
- R18 CTX | 12B 2312-2318 W Cullom street facade
