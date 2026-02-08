# RF Receiver Chain Analysis

## Chain Architecture

```
RF IN (Сигнал из антенны)
             │
             ▼
   ┌─────────────────────┐
   │      DUPLEXER       │  <-- Пассивный входной фильтр
   │  (Разделитель Tx/Rx)│      (ослабляет сигнал и добавляет шум)
   ├─────────────────────┤
   │     Loss = 4 dB     │
   └─────────┬───────────┘
             │
             ▼
   ┌─────────────────────┐
   │        LNA          │  <-- Малошумящий усилитель
   │     (Amplifier)     │      (усиливает полезный сигнал)
   ├─────────────────────┤
   │ Gain (G) = 15 dB    │
   │ Noise (F)= 3 dB     │
   │ IIP3     = 0 dBm    │
   └─────────┬───────────┘
             │
             ▼
   ┌─────────────────────┐
   │    IMAGE FILTER     │  <-- Зеркальный фильтр
   │      (Bandpass)     │      (убирает побочные каналы перед смесителем)
   ├─────────────────────┤
   │     Loss = 4 dB     │
   └─────────┬───────────┘
             │
             ▼
   ┌─────────────────────┐
   │       MIXER         │  <-- Смеситель
   │  (Frequency Conv.)  │      (переносит частоту вниз на IF)
   ├─────────────────────┤
   │ Gain (G) = 6 dB     │
   │ Noise (F)= 6 dB     │
   │ IIP3     = 6 dBm    │
   └─────────┬───────────┘
             │
             ▼
      IF OUT (Промежуточная частота)
```

## Component Specifications

| Stage | Component | Gain (dB) | Noise Figure (dB) | IIP3 (dBm) |
|-------|-----------|-----------|-------------------|------------|
| 1 | DUPLEXER | -4 | 4 | N/A (passive) |
| 2 | LNA | +15 | 3 | 0 |
| 3 | IMAGE FILTER | -4 | 4 | N/A (passive) |
| 4 | MIXER | +6 | 6 | +6 |

## Key Performance Metrics

### Total Gain
**G_total = G₁ + G₂ + G₃ + G₄**
```
G_total = -4 + 15 + (-4) + 6 = +13 dB
```

### Cascaded Noise Figure (Friis Formula)
**F_total = F₁ + (F₂-1)/G₁ + (F₃-1)/(G₁×G₂) + (F₄-1)/(G₁×G₂×G₃)**

Where F and G are in linear units (not dB).

**Result: ~7.56 dB**

### Cascaded IIP3
Using the cascaded IIP3 formula:
**1/IIP3_total = 1/IIP3₁ + G₁/IIP3₂ + G₁×G₂/IIP3₃ + ...**

**Result: ~-3.02 dBm**

## Analysis

### 1. Noise Performance

The **Duplexer** (Stage 1) has the most significant impact on overall noise figure because:
- It's the first component in the chain
- Its 4 dB loss directly adds to system noise
- According to Friis formula, the first stage dominates noise performance

The **LNA** (Stage 2) is critical for overall system sensitivity:
- Its 15 dB gain reduces the noise contribution of subsequent stages
- Its 3 dB noise figure is good for an LNA
- Placement immediately after the duplexer is optimal

### 2. Linearity Performance

The **Mixer** (Stage 4) typically limits the overall IIP3 because:
- It experiences the most gain ahead of it (+7 dB from LNA - losses)
- Its IIP3 of +6 dBm, when referred to the input, becomes the limiting factor

The **LNA** IIP3 of 0 dBm is also a concern:
- With 4 dB loss before it, input-referred IIP3 is -4 dBm
- This creates potential for strong signal overload

### 3. Design Considerations

**Advantages:**
- Good overall gain (+13 dB) for signal amplification
- LNA provides necessary gain before lossy components
- Image filter properly placed before mixer to reject unwanted frequencies

**Potential Issues:**
- Relatively high noise figure (7.56 dB) due to initial duplexer loss
- Modest IIP3 (-3 dBm) may limit handling of strong signals
- Tradeoff between sensitivity and linearity

**Optimization Suggestions:**
1. **Reduce duplexer loss** if possible (each dB saved improves NF by ~1 dB)
2. **Improve LNA IIP3** to handle stronger signals without compression
3. **Consider variable gain** to optimize dynamic range for different signal conditions
4. **Add AGC (Automatic Gain Control)** to prevent overload in strong signal environments

## Dynamic Range

Assuming thermal noise floor of -174 dBm/Hz:
- **Minimum Detectable Signal (MDS):** ~-166.44 dBm/Hz (with 0 dB SNR)
- **Input P1dB (approx):** ~-12.6 dBm
- **Spurious-Free Dynamic Range (SFDR):** ~108.9 dB in 1 Hz bandwidth

For typical FM receiver bandwidth (200 kHz):
- Noise floor increases by 10×log₁₀(200000) = 53 dB
- Effective MDS: ~-113 dBm

## Usage

To run the analysis tool:

```bash
python3 rf_chain_analysis.py
```

This will calculate and display:
- Total cascaded gain
- Cascaded noise figure with per-stage contributions
- Cascaded IIP3 with input-referred values
- Dynamic range metrics
- Sensitivity and linearity analysis

## References

- **Friis Formula:** H.T. Friis, "Noise Figures of Radio Receivers," Proceedings of the IRE, 1944
- **Cascaded IIP3:** Behzad Razavi, "RF Microelectronics," Prentice Hall, 2012
- **Dynamic Range:** Thomas H. Lee, "The Design of CMOS Radio-Frequency Integrated Circuits," Cambridge, 2004
