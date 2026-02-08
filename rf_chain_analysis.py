#!/usr/bin/env python3
"""
RF Receiver Chain Analysis Tool
Calculates cascaded performance parameters for RF receiver chains
"""

import math

def db_to_linear(db):
    """Convert dB to linear power ratio"""
    return 10 ** (db / 10)

def linear_to_db(linear):
    """Convert linear power ratio to dB"""
    return 10 * math.log10(linear)

def dbm_to_watts(dbm):
    """Convert dBm to Watts"""
    return 10 ** ((dbm - 30) / 10)

def watts_to_dbm(watts):
    """Convert Watts to dBm"""
    return 10 * math.log10(watts) + 30

class RFStage:
    """Represents a single stage in the RF chain"""
    def __init__(self, name, gain_db, nf_db, iip3_dbm=None):
        self.name = name
        self.gain_db = gain_db
        self.gain_linear = db_to_linear(gain_db)
        self.nf_db = nf_db
        self.nf_linear = db_to_linear(nf_db)
        self.iip3_dbm = iip3_dbm
        
    def __repr__(self):
        if self.iip3_dbm is not None:
            return f"{self.name}: G={self.gain_db}dB, NF={self.nf_db}dB, IIP3={self.iip3_dbm}dBm"
        else:
            return f"{self.name}: G={self.gain_db}dB, NF={self.nf_db}dB"

class RFChain:
    """Analyzes cascaded RF chain performance"""
    def __init__(self, stages):
        self.stages = stages
        
    def calculate_total_gain(self):
        """Calculate total gain in dB"""
        total_gain_db = sum(stage.gain_db for stage in self.stages)
        return total_gain_db
    
    def calculate_noise_figure(self):
        """Calculate cascaded noise figure using Friis formula
        F_total = F1 + (F2-1)/G1 + (F3-1)/(G1*G2) + ...
        """
        f_total = self.stages[0].nf_linear
        gain_product = 1.0
        
        for i in range(1, len(self.stages)):
            gain_product *= self.stages[i-1].gain_linear
            f_total += (self.stages[i].nf_linear - 1) / gain_product
            
        return linear_to_db(f_total)
    
    def calculate_cascaded_iip3(self):
        """Calculate cascaded IIP3
        1/IIP3_total = 1/IIP3_1 + G1/IIP3_2 + G1*G2/IIP3_3 + ...
        """
        # Filter stages with IIP3 defined
        stages_with_iip3 = [s for s in self.stages if s.iip3_dbm is not None]
        
        if not stages_with_iip3:
            return None
            
        iip3_total_inv = 0
        gain_product = 1.0
        
        for i, stage in enumerate(self.stages):
            if stage.iip3_dbm is not None:
                iip3_watts = dbm_to_watts(stage.iip3_dbm)
                iip3_total_inv += gain_product / iip3_watts
            
            if i < len(self.stages):
                gain_product *= stage.gain_linear
                
        iip3_total_watts = 1 / iip3_total_inv
        return watts_to_dbm(iip3_total_watts)
    
    def analyze(self):
        """Perform complete chain analysis"""
        total_gain = self.calculate_total_gain()
        total_nf = self.calculate_noise_figure()
        total_iip3 = self.calculate_cascaded_iip3()
        
        print("=" * 70)
        print("RF RECEIVER CHAIN ANALYSIS")
        print("=" * 70)
        print()
        
        print("CHAIN COMPONENTS:")
        print("-" * 70)
        for i, stage in enumerate(self.stages, 1):
            print(f"{i}. {stage}")
        print()
        
        print("CASCADED PERFORMANCE:")
        print("-" * 70)
        print(f"Total Gain:         {total_gain:+.2f} dB")
        print(f"Total Noise Figure: {total_nf:.2f} dB")
        if total_iip3 is not None:
            print(f"Cascaded IIP3:      {total_iip3:+.2f} dBm")
        print()
        
        # Calculate individual stage contributions to noise
        print("NOISE FIGURE BREAKDOWN:")
        print("-" * 70)
        self._print_noise_contributions()
        print()
        
        # Calculate IIP3 breakdown
        if total_iip3 is not None:
            print("IIP3 BREAKDOWN:")
            print("-" * 70)
            self._print_iip3_contributions()
            print()
        
        # Dynamic range analysis
        print("DYNAMIC RANGE ANALYSIS:")
        print("-" * 70)
        self._print_dynamic_range(total_nf, total_iip3)
        print()
        
        print("=" * 70)
        
        return {
            'total_gain_db': total_gain,
            'total_nf_db': total_nf,
            'total_iip3_dbm': total_iip3
        }
    
    def _print_noise_contributions(self):
        """Print individual stage contributions to total noise figure"""
        f_total = self.stages[0].nf_linear
        gain_product = 1.0
        
        # First stage
        contribution_db = linear_to_db(self.stages[0].nf_linear)
        print(f"Stage 1 ({self.stages[0].name}): {contribution_db:.2f} dB (100% of NF)")
        
        cumulative_contributions = [self.stages[0].nf_linear]
        
        for i in range(1, len(self.stages)):
            gain_product *= self.stages[i-1].gain_linear
            contribution = (self.stages[i].nf_linear - 1) / gain_product
            cumulative_contributions.append(contribution)
            
            contribution_db = linear_to_db(contribution + 1)
            percentage = (contribution / f_total) * 100
            
            print(f"Stage {i+1} ({self.stages[i].name}): "
                  f"{contribution_db:.2f} dB contribution ({percentage:.1f}% of total NF)")
    
    def _print_iip3_contributions(self):
        """Print which stages dominate IIP3 performance"""
        gain_product = 1.0
        
        for i, stage in enumerate(self.stages):
            if stage.iip3_dbm is not None:
                # IIP3 referred to input
                iip3_input_referred = stage.iip3_dbm - linear_to_db(gain_product)
                print(f"Stage {i+1} ({stage.name}): "
                      f"IIP3={stage.iip3_dbm:+.1f} dBm, "
                      f"Input-referred IIP3={iip3_input_referred:+.1f} dBm")
            else:
                print(f"Stage {i+1} ({stage.name}): No IIP3 specified (passive)")
            
            gain_product *= stage.gain_linear
    
    def _print_dynamic_range(self, total_nf, total_iip3):
        """Calculate and print dynamic range metrics"""
        # Assume thermal noise floor at room temperature (290K)
        # Noise power = kTB where k=1.38e-23, T=290K, B=bandwidth
        # For 1 Hz bandwidth: -174 dBm/Hz
        
        noise_floor_1hz = -174  # dBm/Hz
        
        # Minimum detectable signal (assuming 0 dB SNR requirement)
        mds = noise_floor_1hz + total_nf
        
        print(f"Noise Floor (1 Hz BW): {noise_floor_1hz} dBm/Hz")
        print(f"Minimum Detectable Signal: {mds:.2f} dBm/Hz (with 0 dB SNR)")
        
        if total_iip3 is not None:
            # 1 dB compression point (approximation: IIP3 - 9.6 dB)
            p1db_in = total_iip3 - 9.6
            
            # Spurious-free dynamic range (SFDR)
            # SFDR = 2/3 * (IIP3 - MDS)
            sfdr = (2/3) * (total_iip3 - mds)
            
            print(f"Input P1dB (approx): {p1db_in:+.2f} dBm")
            print(f"Spurious-Free Dynamic Range: {sfdr:.1f} dB (in 1 Hz BW)")


def main():
    """Analyze the RF receiver chain as described"""
    
    # Define the RF chain stages
    stages = [
        RFStage("DUPLEXER", gain_db=-4, nf_db=4, iip3_dbm=None),
        RFStage("LNA", gain_db=15, nf_db=3, iip3_dbm=0),
        RFStage("IMAGE FILTER", gain_db=-4, nf_db=4, iip3_dbm=None),
        RFStage("MIXER", gain_db=6, nf_db=6, iip3_dbm=6),
    ]
    
    # Create and analyze the chain
    chain = RFChain(stages)
    results = chain.analyze()
    
    return results


if __name__ == "__main__":
    main()
