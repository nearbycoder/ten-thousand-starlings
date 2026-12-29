priv fn model(mut k: Kit, card: u32) {
    match card {
        12u32 => card_houses(mut k)
        13u32 => card_phone(mut k)
        14u32 => card_lock(mut k)
        15u32 => card_quay(mut k)
        16u32 => card_bench(mut k)
        17u32 => card_tree(mut k)
        18u32 => card_footbridge(mut k)
        19u32 => card_poles(mut k)
        20u32 => card_hills(mut k)
        21u32 => card_railings(mut k)
        22u32 => card_branches(mut k)
        23u32 => card_strings(mut k)
        50u32 => card_ground(mut k, 0)
        _ => card_ground(mut k, 1)
    }
}
