
priv fn model(mut k: Kit, card: u32) fails { bloodshot.Error } {
    if card == 0u32 { huts(mut k) } else if card == 1u32 { cottage(mut k) } else if card == 2u32 { shelter(mut k) } else if card == 3u32 { pier(mut k) } else if card == 4u32 { wreckarch(mut k) }
    else if card == 10u32 { mole(mut k) } else if card == 11u32 { crane(mut k) } else if card == 12u32 { boat(mut k, 0) } else if card == 13u32 { boat(mut k, 1) }
    else if card == 14u32 { groyne(mut k) } else if card == 15u32 { wreck(mut k) } else if card == 16u32 { seawall(mut k, false) } else if card == 17u32 { seawall(mut k, true) }
    else if card == 18u32 { promlamp(mut k) } else if card == 19u32 { mast(mut k) } else if card == 20u32 { gorse(mut k) } else if card == 21u32 { thrift(mut k) } else if card == 22u32 { thorn(mut k) }
    else if card == 23u32 { maud(mut k)? } else if card == 24u32 { wheel(mut k) } else if card == 25u32 { wheelframe(mut k) } else if card <= 32u32 { ground(mut k, (card - 30u32).to_u64())? }
}
