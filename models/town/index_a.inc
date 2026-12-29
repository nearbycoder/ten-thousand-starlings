priv fn model(mut k: Kit, card: u32) {
    match card {
        0u32 => card_terrace(mut k)
        1u32 => card_pub(mut k)
        2u32 => card_viaduct(mut k)
        3u32 => card_train(mut k)
        4u32 => card_lamp(mut k)
        5u32 => card_boat(mut k)
        6u32 => card_terrace2(mut k)
        7u32 => card_church(mut k)
        8u32 => card_chimney(mut k)
        9u32 => card_mill(mut k)
        10u32 => card_gas(mut k)
        _ => card_roofs(mut k)
    }
}
