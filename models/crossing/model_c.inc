priv fn model(card: u32) -> Kit fails { bloodshot.Error } {
    if card == 0u32 { cloud(Bank { w: 34.0, h: 17.0, n: 120, seed: 3, kind: 0u32 }) }
    else if card == 1u32 { cloud(Bank { w: 48.0, h: 12.0, n: 130, seed: 21, kind: 1u32 }) }
    else if card == 2u32 { cloud(Bank { w: 48.0, h: 12.0, n: 190, seed: 37, kind: 2u32 }) }
    else if card == 3u32 { cloud(Bank { w: 56.0, h: 11.0, n: 150, seed: 55, kind: 3u32 }) }
    else if card == 4u32 { cloud(Bank { w: 34.0, h: 19.0, n: 130, seed: 71, kind: 4u32 }) }
    else if card == 5u32 { moon() }
    else if card == 6u32 { swell(1, 24.0, 2.2, 1.0) }
    else { swell(4, 24.0, 1.5, 1.4) }
}
