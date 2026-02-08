# LA1175
FM tuner using LA1175 / KiCad project

## RF Receiver Chain Analysis

This project includes RF chain analysis tools for the receiver front-end:

- **[RF_CHAIN_ANALYSIS.md](RF_CHAIN_ANALYSIS.md)** - Detailed documentation of the RF receiver chain architecture
- **[rf_chain_calculator.py](rf_chain_calculator.py)** - Python script to calculate cascade parameters

### Quick Analysis

Run the RF chain calculator:
```bash
python3 rf_chain_calculator.py
```

This calculates:
- Total cascade gain
- System noise figure (Friis formula)
- Third-order intercept point (IIP3)
- Receiver sensitivity
- Spurious-Free Dynamic Range (SFDR)

### Receiver Chain Components

1. **Duplexer** (4 dB loss) - Tx/Rx separator
2. **LNA** (15 dB gain, 3 dB NF, 0 dBm IIP3) - Low noise amplifier
3. **Image Filter** (4 dB loss) - Bandpass filter
4. **Mixer** (6 dB gain, 6 dB NF, 6 dBm IIP3) - Frequency converter

### Performance Summary

- **Total Gain**: +13.0 dB
- **Noise Figure**: 7.58 dB
- **Sensitivity**: -103.4 dBm (200 kHz BW, 10 dB SNR)
- **SFDR**: 67.5 dB
