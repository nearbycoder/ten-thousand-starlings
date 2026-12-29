priv fn model(card: u32) -> Kit fails { bloodshot.Error } {
    if card == 0u32 { cliffs() }
    else if card == 1u32 { headland() }
    else if card == 2u32 { village() }
    else if card == 3u32 { quay() }
    else if card == 4u32 { reeds(5) }
    else if card == 5u32 { fartree() }
    else if card == 6u32 { let k = new_kit(0.0, 7.4, 16.6); pine(mut k, -0.8, 0.0, 0.0, 13.6, 1.8, 6); move k }
    else if card == 7u32 { let k = new_kit(0.0, 6.4, 15.2); cypress(mut k, -2.6, 0.0, -0.6, 11.0, 3); cypress(mut k, 0.2, 0.0, 0.0, 13.2, 8); cypress(mut k, 2.7, 0.0, -0.4, 9.4, 5); move k }
    else { let k = new_kit(0.6, 5.6, 14.0); palm(mut k, 0.0, 0.0, 0.0, 9.0, 1.5, 4); move k }
}
