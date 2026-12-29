
priv fn model(card: u64) -> Kit {
    let k = new_kit(-1.0, -1.0, 11.0, 5.0)
    k.n = card * 1000 + 1
    match card {
        0 => staging(mut k, 0.0, 10.0, 1.45, true)
        1 => pier_end(mut k)
        2 => maud(mut k)
        3 => k.bed(-3.0, 3.0, -0.4, -0.8, 0.8, 420, 2.1, 3.1, 0.10, straw(), plume())
        4 => k.bed(-1.9, 1.9, -0.4, -0.6, 0.6, 210, 1.7, 2.7, 0.16, straw(), plume())
        5 => k.bed(-3.4, 3.4, -0.4, -0.8, 0.8, 330, 1.2, 1.9, 0.12, v(0.30, 0.235, 0.090), plume())
        6 => reeds_far(mut k)
        7 => alder(mut k)
        8 => willow(mut k)
        9 => scrub(mut k)
        10 => windmill(mut k)
        11 => sails(mut k)
        12 => boathouse(mut k)
        13 => boat_blue(mut k)
        14 => boat_red(mut k)
        15 => wreck(mut k)
        16 => gate(mut k)
        17 => fence(mut k)
        18 => eel_rack(mut k)
        19 => footbridge(mut k)
        20 => hide(mut k)
        21 => church(mut k)
        22 => treeline(mut k)
        23 => hills(mut k)
        24 => sedge(mut k, 0)
        25 => sedge(mut k, 1)
        26 => mudflat(mut k, false)
        27 => mudflat(mut k, true)
        28 => turf(mut k)
        _ => {}
    }
    k
}
