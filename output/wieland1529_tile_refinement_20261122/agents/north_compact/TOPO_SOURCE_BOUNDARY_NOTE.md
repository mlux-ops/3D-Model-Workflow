# Topo source-boundary inspection
2026-11-22. Read-only pixel inspection for the visualization integrator; no edited/exported texture or native assignment.

The exact supplier image for SKU 100308549 was examined at its full 1920 x 1440 resolution:
https://media-prod.porcelanosa.com/media/catalog/product/cache/74c1057f7991b4edb2bc7bdaa94de933/1/0/100308549_T.jpg

Source SHA256: 2d804159f8cb8e104dcdd6ee952af5b65044385055311951676344e922dee3a5. The byte hash was unchanged after inspection. It is an RGB JPEG with no embedded ICC profile or EXIF entries. No calibrated physical color is inferred.

The image shows one nearly square tile against a light canvas, with edge rounding/bevel and cast shadow. Central-band luminance profiles locate a transition region around X 365–368 to 1550–1553, Y 126–129 to 1311–1314 pixels, depending on threshold. At a 50-level deficit from the canvas the inclusive span is 368,129 through 1550,1311: 1183 x 1183 pixels. These are pixel/contrast observations, not proof of exact physical print scale or finished tile-edge locations.

A conservative candidate inspection window is pixel-edge rectangle [376,136,1544,1304], 1168 x 1168 pixels, inside the visually observed edge band. It remains a proposed region for independent review, not a released texture. Cropping an interior region and then stretching it back to the full 1200 mm stock would change print scale; preserve the parent full-face calibration and actual trim offsets if a genuine stock-face mapping is accepted.

The r04a unique-strip plan could reduce repeated landmarks only after the whole-face/physical-size relationship and usable edge losses are accepted. Its stock allowance must also accommodate image-edge exclusion where that exclusion corresponds to a real cut, actual kerfs and outer trimming. Do not erase clouding, invent other faces from supplier room scenes or fabricate normal/roughness maps.

Machine receipt: references/TOPO_BOUNDARY_INSPECTION.json. Method: inspect_topo_boundary.py. Independent acceptance of the face bounds, sample/lot and native appearance remains open.
