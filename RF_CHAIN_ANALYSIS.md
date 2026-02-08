# RF Receiver Chain Analysis

## Chain Architecture

```
RF IN (Signal from antenna)
         │
         ▼
┌─────────────────────┐
│      DUPLEXER       │  <-- Passive input filter
│  (Tx/Rx Separator)  │      (attenuates signal and adds noise)
├─────────────────────┤
│     Loss = 4 dB     │
└─────────┬───────────┘
         │
         ▼
┌─────────────────────┐
│        LNA          │  <-- Low Noise Amplifier
│     (Amplifier)     │      (amplifies useful signal)
├─────────────────────┤
│ Gain (G) = 15 dB    │
│ Noise (F)= 3 dB     │
│ IIP3     = 0 dBm    │
└─────────┬───────────┘
         │
         ▼
┌─────────────────────┐
│    IMAGE FILTER     │  <-- Image rejection filter
│      (Bandpass)     │      (removes spurious channels before mixer)
├─────────────────────┤
│     Loss = 4 dB     │
└─────────┬───────────┘
         │
         ▼
┌─────────────────────┐
│       MIXER         │  <-- Mixer
│  (Frequency Conv.)  │      (down-converts to IF)
├─────────────────────┤
│ Gain (G) = 6 dB     │
│ Noise (F)= 6 dB     │
│ IIP3     = 6 dBm    │
└─────────┬───────────┘
         │
         ▼
  IF OUT (Intermediate Frequency)
```

## Component Specifications

### Stage 1: Duplexer
- **Type**: Passive filter (Tx/Rx separator)
- **Loss**: 4 dB
- **Function**: Separates transmit and receive paths, adds insertion loss

### Stage 2: LNA (Low Noise Amplifier)
- **Gain**: 15 dB
- **Noise Figure**: 3 dB
- **IIP3**: 0 dBm
- **Function**: Provides initial amplification with minimal noise contribution

### Stage 3: Image Filter
- **Type**: Bandpass filter
- **Loss**: 4 dB
- **Function**: Rejects image frequency before mixer

### Stage 4: Mixer
- **Gain**: 6 dB
- **Noise Figure**: 6 dB
- **IIP3**: 6 dBm
- **Function**: Down-converts RF to IF

## Cascade Analysis

Use the `rf_chain_calculator.py` script to calculate overall system parameters:

- **Total Gain**: Cascade gain through all stages
- **Noise Figure**: Friis cascade noise figure
- **IIP3**: Cascade third-order intercept point
- **Sensitivity**: Minimum detectable signal
- **Dynamic Range**: SFDR (Spurious-Free Dynamic Range)

### Formulas Used

#### Cascade Gain
```
G_total [dB] = G1 + G2 + G3 + G4
```

#### Cascade Noise Figure (Friis Formula)
```
F_total = F1 + (F2-1)/G1 + (F3-1)/(G1*G2) + (F4-1)/(G1*G2*G3)
```

Where:
- F = linear noise factor (10^(NF_dB/10))
- G = linear gain (10^(Gain_dB/10))

#### Cascade IIP3
```
1/IIP3_total = 1/IIP3_1 + G1/IIP3_2 + (G1*G2)/IIP3_3 + (G1*G2*G3)/IIP3_4
```

## Usage

Run the analysis script:
```bash
python3 rf_chain_calculator.py
```

This will output:
- Individual stage parameters
- Cascade calculations
- System performance metrics
- Sensitivity and dynamic range analysis
