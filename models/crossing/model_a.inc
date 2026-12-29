priv fn model(card: u32) -> Kit fails { bloodshot.Error } {
    if card == 0u32 { ferry() } else if card == 1u32 { coaster() } else if card == 2u32 { trawler() } else { buoy() }
}
