# Twelve ways the picture is made

Every pair below is one frozen moment of the shipped game, drawn twice: once with everything on, once with that one technique off. Same camera, same birds, same second. You can do it yourself in the game: Settings, Graphics lab.

`-on` and `-off` are the full 1920x1080 frames. `-detail` is the 640x360 part of the frame that changes most, off on the left and on on the right. They are made by `tools/shot.sh` (`pair=N`) and filed by `tools/proof.py`, which also prints how much changes.

| | Technique | What to look at | Where it lives |
| --- | --- | --- | --- |
| 1 | **Procedural noise** | The sky is brushwork. Off, the same colours with no hand in them. | `Painted.hlsl` PNoise, PDabs; `WorldSky`, `WorldCard`, `Bird` |
| 2 | **Normal maps** | The low sun rakes the chalk stack. Off, it is a flat cut-out. | every card's `_nrm`, `WorldCard`, `TreeCard`, `Bird` |
| 3 | **Roughness maps** | Wet mud and water take the shine, dry things do not. | blue channel of `_nrm`, `PaintedLightEx` |
| 4 | **Ambient occlusion** | Corners, eaves, and the foot of everything where it meets the ground. | alpha of `_nrm`, `PaintedLightEx` |
| 5 | **Soft directional shadows** | Shadows of the things themselves and of the flock on water and wood. | URP main light, `SunShadow`, `FlockShadow` |
| 6 | **Subsurface scattering** | Canvas, reeds and wings with the sun behind them. | green channel of `_ext`, `PaintedLightEx`, `Bird` |
| 7 | **Planar reflection** | The whole scene drawn again upside down, with the flock in it. | `Mirror` camera, `WorldWater` |
| 8 | **Caustics** | Ripples of light thrown up under the pier. | `CausticNet` in `Painted.hlsl` |
| 9 | **Fresnel rim light** | The last of the sun round the edge of every bird. | `PaintedLightEx`, `Bird` |
| 10 | **Volumetric fog** | Distance, drifting banks, and shafts. Off, the church jumps forward. | `FogAmount`, `WorldMist`, `WorldShaft` |
| 11 | **Emissive bloom** | Lamps and windows spill over. | `WorldView` volume, emissive in `_ext` |
| 12 | **ACES tone mapping** | Deep blacks and lamps that go white before they go flat. | `WorldView` volume |

## 1. Procedural noise

The sky is brushwork. Off, the same colours with no hand in them. [On](graphics/01-noise-on.jpg) and [off](graphics/01-noise-off.jpg), full size.

![Procedural noise: off on the left, on on the right](graphics/01-noise-detail.jpg)

## 2. Normal maps

The low sun rakes the chalk stack. Off, it is a flat cut-out. [On](graphics/02-normals-on.jpg) and [off](graphics/02-normals-off.jpg), full size.

![Normal maps: off on the left, on on the right](graphics/02-normals-detail.jpg)

## 3. Roughness maps

Wet mud and water take the shine, dry things do not. [On](graphics/03-roughness-on.jpg) and [off](graphics/03-roughness-off.jpg), full size.

![Roughness maps: off on the left, on on the right](graphics/03-roughness-detail.jpg)

## 4. Ambient occlusion

Corners, eaves, and the foot of everything where it meets the ground. [On](graphics/04-ao-on.jpg) and [off](graphics/04-ao-off.jpg), full size.

![Ambient occlusion: off on the left, on on the right](graphics/04-ao-detail.jpg)

## 5. Soft directional shadows

Shadows of the things themselves and of the flock on water and wood. [On](graphics/05-shadows-on.jpg) and [off](graphics/05-shadows-off.jpg), full size.

![Soft directional shadows: off on the left, on on the right](graphics/05-shadows-detail.jpg)

## 6. Subsurface scattering

Canvas, reeds and wings with the sun behind them. [On](graphics/06-subsurface-on.jpg) and [off](graphics/06-subsurface-off.jpg), full size.

![Subsurface scattering: off on the left, on on the right](graphics/06-subsurface-detail.jpg)

## 7. Planar reflection

The whole scene drawn again upside down, with the flock in it. [On](graphics/07-reflection-on.jpg) and [off](graphics/07-reflection-off.jpg), full size.

![Planar reflection: off on the left, on on the right](graphics/07-reflection-detail.jpg)

## 8. Caustics

Ripples of light thrown up under the pier. [On](graphics/08-caustics-on.jpg) and [off](graphics/08-caustics-off.jpg), full size.

![Caustics: off on the left, on on the right](graphics/08-caustics-detail.jpg)

## 9. Fresnel rim light

The last of the sun round the edge of every bird. [On](graphics/09-rim-on.jpg) and [off](graphics/09-rim-off.jpg), full size.

![Fresnel rim light: off on the left, on on the right](graphics/09-rim-detail.jpg)

## 10. Volumetric fog

Distance, drifting banks, and shafts. Off, the church jumps forward. [On](graphics/10-fog-on.jpg) and [off](graphics/10-fog-off.jpg), full size.

![Volumetric fog: off on the left, on on the right](graphics/10-fog-detail.jpg)

## 11. Emissive bloom

Lamps and windows spill over. [On](graphics/11-bloom-on.jpg) and [off](graphics/11-bloom-off.jpg), full size.

![Emissive bloom: off on the left, on on the right](graphics/11-bloom-detail.jpg)

## 12. ACES tone mapping

Deep blacks and lamps that go white before they go flat. [On](graphics/12-aces-on.jpg) and [off](graphics/12-aces-off.jpg), full size.

![ACES tone mapping: off on the left, on on the right](graphics/12-aces-detail.jpg)
