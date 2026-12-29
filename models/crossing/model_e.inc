priv fn model(card: u32) -> Kit fails { bloodshot.Error } {
    if card == 0u32 { lightfloat() } else if card == 1u32 { fort() } else if card == 2u32 { tallship() } else if card == 3u32 { whale_back() } else if card == 4u32 { whale_tail() } else if card == 5u32 { maud()? }
    else if card == 6u32 { containership() } else if card == 7u32 { pilot() } else { seaarch() }
}
