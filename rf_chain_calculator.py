#!/usr/bin/env python3
"""
RF Receiver Chain Calculator

Calculates cascade parameters for an RF receiver chain including:
- Total gain
- Cascade noise figure (Friis formula)
- Cascade IIP3
- Sensitivity
- Dynamic range (SFDR)
"""

import math

class RFStage:
    """Represents a single RF stage in the chain"""
    
    def __init__(self, name, gain_db=0, nf_db=0, iip3_dbm=None):
        """
        Initialize RF stage
        
        Args:
            name: Stage name
            gain_db: Gain in dB (negative for loss)
            nf_db: Noise figure in dB
            iip3_dbm: Input third-order intercept point in dBm
        """
        self.name = name
        self.gain_db = gain_db
        self.nf_db = nf_db
        self.iip3_dbm = iip3_dbm
        
        # Convert to linear
        self.gain_linear = 10 ** (gain_db / 10)
        self.nf_linear = 10 ** (nf_db / 10)
        self.iip3_mw = 10 ** (iip3_dbm / 10) if iip3_dbm is not None else None
    
    def __str__(self):
        if self.iip3_dbm is not None:
            return f"{self.name:15s}: Gain={self.gain_db:+6.1f} dB, NF={self.nf_db:5.1f} dB, IIP3={self.iip3_dbm:+6.1f} dBm"
        else:
            return f"{self.name:15s}: Gain={self.gain_db:+6.1f} dB, NF={self.nf_db:5.1f} dB"


class RFChain:
    """Represents a cascade of RF stages"""
    
    def __init__(self):
        self.stages = []
    
    def add_stage(self, stage):
        """Add a stage to the chain"""
        self.stages.append(stage)
    
    def calculate_cascade_gain(self):
        """Calculate total cascade gain in dB"""
        total_gain_db = sum(stage.gain_db for stage in self.stages)
        return total_gain_db
    
    def calculate_cascade_nf(self):
        """Calculate cascade noise figure using Friis formula"""
        if not self.stages:
            return 0
        
        # Start with first stage noise factor
        nf_cascade = self.stages[0].nf_linear
        
        # Accumulated gain for each subsequent stage
        gain_product = self.stages[0].gain_linear
        
        # Add contribution from subsequent stages
        for i in range(1, len(self.stages)):
            stage = self.stages[i]
            nf_cascade += (stage.nf_linear - 1) / gain_product
            gain_product *= stage.gain_linear
        
        # Convert back to dB
        nf_cascade_db = 10 * math.log10(nf_cascade)
        return nf_cascade_db
    
    def calculate_cascade_iip3(self):
        """Calculate cascade IIP3"""
        # Filter stages that have IIP3 defined
        stages_with_iip3 = [s for s in self.stages if s.iip3_mw is not None]
        
        if not stages_with_iip3:
            return None
        
        # Calculate 1/IIP3_total
        iip3_inv = 0
        gain_product = 1.0  # Linear gain product
        
        for i, stage in enumerate(self.stages):
            if stage.iip3_mw is not None:
                # Add contribution: gain_product / IIP3_stage
                iip3_inv += gain_product / stage.iip3_mw
            
            # Update gain product for next stage
            gain_product *= stage.gain_linear
        
        # Calculate IIP3_total
        if iip3_inv > 0:
            iip3_total_mw = 1.0 / iip3_inv
            iip3_total_dbm = 10 * math.log10(iip3_total_mw)
            return iip3_total_dbm
        
        return None
    
    def calculate_sensitivity(self, bandwidth_hz=200000, snr_db=10):
        """
        Calculate sensitivity (minimum detectable signal)
        
        Args:
            bandwidth_hz: Receiver bandwidth in Hz (default 200 kHz for FM)
            snr_db: Required SNR in dB (default 10 dB)
        
        Returns:
            Sensitivity in dBm
        """
        # Thermal noise floor: -174 dBm/Hz at room temperature
        noise_floor_dbm = -174 + 10 * math.log10(bandwidth_hz)
        
        # Add cascade NF and required SNR
        nf_cascade_db = self.calculate_cascade_nf()
        sensitivity_dbm = noise_floor_dbm + nf_cascade_db + snr_db
        
        return sensitivity_dbm
    
    def calculate_sfdr(self):
        """
        Calculate Spurious-Free Dynamic Range (SFDR)
        
        SFDR is limited by third-order intermodulation products.
        SFDR = 2/3 * (IIP3 - Noise_Floor)
        """
        iip3_dbm = self.calculate_cascade_iip3()
        if iip3_dbm is None:
            return None
        
        # Use sensitivity as noise floor reference
        sensitivity_dbm = self.calculate_sensitivity()
        
        # SFDR in dB
        sfdr_db = (2/3) * (iip3_dbm - sensitivity_dbm)
        
        return sfdr_db
    
    def print_analysis(self):
        """Print complete chain analysis"""
        print("=" * 80)
        print("RF RECEIVER CHAIN ANALYSIS")
        print("=" * 80)
        print("\nINDIVIDUAL STAGES:")
        print("-" * 80)
        
        for i, stage in enumerate(self.stages, 1):
            print(f"{i}. {stage}")
        
        print("\n" + "=" * 80)
        print("CASCADE ANALYSIS:")
        print("=" * 80)
        
        total_gain = self.calculate_cascade_gain()
        print(f"Total Gain:              {total_gain:+7.2f} dB")
        
        nf_cascade = self.calculate_cascade_nf()
        print(f"Cascade Noise Figure:     {nf_cascade:7.2f} dB")
        
        iip3_cascade = self.calculate_cascade_iip3()
        if iip3_cascade is not None:
            print(f"Cascade IIP3:            {iip3_cascade:+7.2f} dBm")
        
        print("\n" + "=" * 80)
        print("SYSTEM PERFORMANCE:")
        print("=" * 80)
        
        sensitivity = self.calculate_sensitivity()
        print(f"Sensitivity (200 kHz BW, 10 dB SNR): {sensitivity:7.2f} dBm")
        
        sfdr = self.calculate_sfdr()
        if sfdr is not None:
            print(f"SFDR (Spurious-Free Dynamic Range):  {sfdr:7.2f} dB")
        
        # Calculate 1 dB compression point (approximation: OIP3 - 10 dB)
        if iip3_cascade is not None:
            oip3 = iip3_cascade + total_gain
            p1db_out = oip3 - 10
            p1db_in = p1db_out - total_gain
            print(f"Output 1dB Compression (approx):     {p1db_out:+7.2f} dBm")
            print(f"Input 1dB Compression (approx):      {p1db_in:+7.2f} dBm")
        
        print("=" * 80)


def main():
    """Main function to analyze the RF receiver chain"""
    
    # Create the RF chain
    chain = RFChain()
    
    # Add stages according to the diagram
    # Note: For passive components (duplexer, filter), gain is negative (loss)
    #       and NF = Loss (in dB) for passive components at room temperature
    
    # Stage 1: Duplexer (4 dB loss)
    duplexer = RFStage(
        name="Duplexer",
        gain_db=-4,
        nf_db=4,  # NF = Loss for passive component
        iip3_dbm=None  # Passive device, very high IIP3 (not limiting)
    )
    chain.add_stage(duplexer)
    
    # Stage 2: LNA
    lna = RFStage(
        name="LNA",
        gain_db=15,
        nf_db=3,
        iip3_dbm=0
    )
    chain.add_stage(lna)
    
    # Stage 3: Image Filter (4 dB loss)
    image_filter = RFStage(
        name="Image Filter",
        gain_db=-4,
        nf_db=4,  # NF = Loss for passive component
        iip3_dbm=None  # Passive device, very high IIP3 (not limiting)
    )
    chain.add_stage(image_filter)
    
    # Stage 4: Mixer
    mixer = RFStage(
        name="Mixer",
        gain_db=6,
        nf_db=6,
        iip3_dbm=6
    )
    chain.add_stage(mixer)
    
    # Print complete analysis
    chain.print_analysis()
    
    print("\nNOTES:")
    print("- Passive components (filters) have NF = Loss (dB)")
    print("- LNA placement after duplexer is critical for good system NF")
    print("- Image filter placement before mixer prevents spurious mixing products")
    print("- SFDR calculation assumes two-tone test for third-order intermodulation")


if __name__ == "__main__":
    main()
