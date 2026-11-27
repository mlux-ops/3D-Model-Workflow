"""Create coordination elevations from retained native element envelopes.
These diagrams are not native renderings, field dimensions or fabrication drawings.
"""
from pathlib import Path
from html import escape
import json

role=Path(__file__).resolve().parent
basis=json.loads((role/"ELEVATION_BASIS.json").read_text(encoding="utf-8"))
schemes=json.loads((role/"SCHEME_MATRIX.json").read_text(encoding="utf-8"))["candidateGroups"]
summary=[]
for unit in ("North","South"):
    course_studies=[]
    data=basis["units"][unit]
    geometry=data["retainedGeometry"]
    shelf=next(v for k,v in geometry.items() if "shelf" in k)
    vessel=next(v for k,v in geometry.items() if "vessel" in k)
    mirror=next(v for k,v in geometry.items() if "mirror" in k)
    faucet=data["faucet"]
    floor=data["floorPlaneZ"]
    x0,x1=shelf["bounds"][0]
    top=mirror["bounds"][2][1]
    width=(x1-x0)/0.0254
    height=(top-floor)/0.0254
    scale=4.2
    wall_top=118
    wall_bottom=wall_top+height*scale
    cols=[82,470]
    colors=["#6b6255","#907c5f"] if unit=="North" else ["#d6cbb9","#d3cbb6"]
    selected=schemes[:2] if unit=="North" else schemes[2:]
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 800 800">']
    svg += ['<rect width="800" height="800" fill="#faf8f3"/>',
            '<style>text{font-family:Arial,Helvetica,sans-serif;fill:#292824} .small{font-size:11px} .label{font-size:12px} .head{font-size:18px;font-weight:600} .dim{stroke:#827d72;stroke-width:.8;fill:none} .bound{stroke:#292824;stroke-width:1.4;fill:none}</style>',
            f'<text x="32" y="30" class="head">{unit.upper()} POWDER | A / B COORDINATION ELEVATIONS</text>',
            '<text x="32" y="51" class="label">r02 scheme study / r01 fixture positions retained. Native dimensions; not field measurements.</text>',
            '<text x="32" y="70" class="small">The wall outline uses the shelf span and mirror top as provisional design limits. Verify actual host boundaries.</text>']
    def mapx(x,left):
        u=(x-x0)/(x1-x0) if unit=="North" else (x1-x)/(x1-x0)
        return left+u*width*scale
    def mapz(z):
        return wall_top+(top-z)/0.0254*scale
    def box(bounds,left,fill,stroke="#403e39",dashed=False):
        xs=[mapx(v,left) for v in bounds[0]]
        ys=[mapz(v) for v in bounds[2]]
        dash=' stroke-dasharray="3 2"' if dashed else ''
        return f'<rect x="{min(xs):.2f}" y="{min(ys):.2f}" width="{abs(xs[1]-xs[0]):.2f}" height="{abs(ys[1]-ys[0]):.2f}" fill="{fill}" stroke="{stroke}" stroke-width="1"{dash}/>'
    for i,left in enumerate(cols):
        scheme=selected[i]
        ww=width*scale
        svg.append(f'<text x="{left-35}" y="94" class="label">{escape(scheme["id"]+" | "+scheme["name"])}</text>')
        svg.append(f'<rect x="{left:.2f}" y="{wall_top}" width="{ww:.2f}" height="{height*scale:.2f}" fill="{colors[i]}" stroke="#857f71" stroke-dasharray="4 2"/>')
        # Tile modules are shown only on the two wall regions beside the mirror.
        mleft=min(mapx(v,left) for v in mirror["bounds"][0])
        mright=max(mapx(v,left) for v in mirror["bounds"][0])
        # Horizontal lines indicate joint centres, including the study joint allowance.
        # Real host boundaries and perimeter clearances remain unknown.
        grout=scheme["groutStudyMm"]/1000
        shelf_z=shelf["bounds"][2][1]
        upper=top-shelf_z
        if scheme["id"]=="N-PW-A":
            body=32*0.0254  # Nominal only: actual Espresso work size is held.
            joints=[shelf_z+body+grout/2,shelf_z+2*body+1.5*grout]
            cut_note="Nominal 32 in body / actual work size held"
            layout={"basis":"Nominal 32 in body, shelf datum; actual work size held","bodyMm":body*1000,"jointMm":grout*1000,"provisionalUpperCutMm":(upper-2*body-2*grout)*1000}
        else:
            body=scheme["sizeManufacturerMm"][1]/1000
            bottom_cut=(upper-body-2*grout)/2
            joints=[shelf_z+bottom_cut+grout/2,shelf_z+bottom_cut+body+1.5*grout]
            cut_note=f'{body*1000:.0f} mm body / {grout*1000:.0f} mm study joints'
            layout={"basis":"Mirror-height envelope only; actual host/perimeter held","bodyMm":body*1000,"jointMm":grout*1000,"provisionalBalancedEndCutMm":bottom_cut*1000}
        layout.update({"scheme":scheme["id"],"upperEnvelopeMm":upper*1000,"jointCenterZ":joints,"fieldDimensions":False})
        course_studies.append(layout)
        if scheme["id"]=="S-PW-B":
            # Do not draw arbitrary equally spaced lines as a substitute for real Reed.
            svg.append(f'<text x="{left+5:.2f}" y="{wall_bottom-12:.2f}" font-size="9" fill="#403b32">Grooves vertical; true profile not shown</text>')
        else:
            note_ink="#403b32" if unit=="South" else "#f5f1e8"
            svg.append(f'<text x="{left+5:.2f}" y="{wall_bottom-12:.2f}" font-size="9" fill="{note_ink}">Course study; lower set-out pending</text>')
        for z in joints:
            yy=mapz(z)
            for xa,xb in ((left,mleft),(mright,left+ww)):
                svg.append(f'<line x1="{xa:.2f}" y1="{yy:.2f}" x2="{xb:.2f}" y2="{yy:.2f}" stroke="#8b8171" stroke-width="1"/>')
        svg.append(box(mirror["bounds"],left,"#e6ebe8","#5c6864"))
        svg.append(box(faucet["bounds"],left,"#b7955f","#6e5736",True))
        svg.append(box(vessel["bounds"],left,"#45413b","#201f1b"))
        svg.append(box(shelf["bounds"],left,"#e7dfce","#827968"))
        for acc in data["accessories"]:
            if acc["sku"]=="41746250":
                svg.append(box(acc["bounds"],left,"#f1eee5","#9c8967"))
        svg.append(f'<line x1="{left-14:.2f}" y1="{wall_top}" x2="{left-14:.2f}" y2="{wall_bottom:.2f}" class="dim"/>')
        svg.append(f'<text x="{left-23:.2f}" y="{wall_top+height*scale/2:.2f}" transform="rotate(-90 {left-23:.2f} {wall_top+height*scale/2:.2f})" text-anchor="middle" class="small">{height:.2f} in: floor to existing mirror top</text>')
        sy=mapz(shelf["bounds"][2][1])
        svg.append(f'<text x="{left:.2f}" y="{wall_bottom+22:.2f}" class="small">Shelf span {width:.2f} in | top {(shelf["bounds"][2][1]-floor)/.0254:.2f} in AFF</text>')
        svg.append(f'<text x="{left:.2f}" y="{wall_bottom+39:.2f}" class="small">Mirror 18.00 x {(mirror["bounds"][2][1]-mirror["bounds"][2][0])/.0254:.2f} in, retained</text>')
        svg.append(f'<text x="{left:.2f}" y="{wall_bottom+56:.2f}" class="small">Vessel 17.00 x 4.00 in front envelope, retained</text>')
        svg.append(f'<text x="{left:.2f}" y="{wall_bottom+73:.2f}" font-family="Helvetica" font-size="10" fill="#403b32">{escape(cut_note)}</text>')
    svg += ['<line x1="32" y1="689" x2="768" y2="689" stroke="#c4bcae"/>',
            '<text x="32" y="711" class="label">Retained Vivenis 75042141 is deck mounted; dashed box shows its native front envelope.</text>',
            '<text x="32" y="731" class="small">Mirror, shelf, vessel and faucet are plotted from existing receipt bounds. Faucet/stone silhouettes are schematic.</text>',
            '<text x="32" y="749" class="small">Colors are diagram keys. These are not renders, sample approvals, exact grout schedules or a lighting study.</text>',
            '<text x="32" y="767" class="small">Native orthographic A/B views with unchanged fixtures and matched lighting are required from the visualization integrator.</text>',
            '<text x="32" y="786" class="small">r02 review draft / North B replaced; South B reserve / Critic readback, technical QA and prime signoff pending.</text>',
            '</svg>']
    # Explicit SVG attributes keep the preview renderer from dropping CSS classes.
    rendered="\n".join(svg)+"\n"
    rendered=rendered.replace('class="head"','font-family="Helvetica" font-size="18" font-weight="bold" fill="#292824"')
    rendered=rendered.replace('class="label"','font-family="Helvetica" font-size="12" fill="#292824"')
    rendered=rendered.replace('class="small"','font-family="Helvetica" font-size="11" fill="#292824"')
    rendered=rendered.replace('class="dim"','stroke="#827d72" stroke-width="0.8" fill="none"')
    (role/(unit.upper()+"_POWDER_ELEVATIONS.svg")).write_text(rendered,encoding="utf-8")
    summary.append({"unit":unit,"shelfSpanIn":width,"shelfTopAffIn":(shelf["bounds"][2][1]-floor)/.0254,"mirrorHeightIn":(mirror["bounds"][2][1]-mirror["bounds"][2][0])/.0254,"floorToMirrorTopIn":height,"courseStudies":course_studies})
(role/"ELEVATION_DIMENSIONS.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
print(json.dumps(summary,indent=2))
