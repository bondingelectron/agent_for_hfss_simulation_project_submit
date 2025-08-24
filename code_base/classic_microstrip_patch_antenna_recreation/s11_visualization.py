"""
S11 Parameter Visualization Script
This script visualizes S-parameters vs frequency from simulation data
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

def load_s11_data(file_path):
    """Load S11 data from CSV file"""
    try:
        # Read CSV file
        df = pd.read_csv(file_path)
        
        # Extract frequency and S11 data
        frequencies = []
        s11_values = []
        
        for index, row in df.iterrows():
            # Handle frequency format (remove 'GHz' suffix)
            freq_str = str(row['Frequency(GHz)']).replace('GHz', '').strip()
            frequencies.append(float(freq_str))
            s11_values.append(float(row['S11(dB)']))
        
        return np.array(frequencies), np.array(s11_values)
        
    except Exception as e:
        print(f"Error loading data: {str(e)}")
        raise

def create_s11_plot(frequencies, s11_values, title="S11 vs Frequency"):
    """Create S11 parameter plot"""
    plt.figure(figsize=(12, 8))
    
    # Plot S11 data
    plt.plot(frequencies, s11_values, 'b-', linewidth=2, label='S11 (dB)')
    
    # Add -10dB reference line
    plt.axhline(y=-10, color='r', linestyle='--', alpha=0.7, label='-10 dB reference')
    
    # Find resonant frequency (minimum S11)
    min_s11_idx = np.argmin(s11_values)
    resonant_freq = frequencies[min_s11_idx]
    min_s11 = s11_values[min_s11_idx]
    
    # Mark resonant point
    plt.plot(resonant_freq, min_s11, 'ro', markersize=8, 
             label=f'Resonance: {resonant_freq:.3f} GHz, S11: {min_s11:.2f} dB')
    
    # Calculate bandwidth at -10dB
    below_threshold = s11_values < -10
    if np.any(below_threshold):
        valid_indices = np.where(below_threshold)[0]
        bandwidth_low = frequencies[valid_indices[0]]
        bandwidth_high = frequencies[valid_indices[-1]]
        bandwidth = bandwidth_high - bandwidth_low
        relative_bw = (bandwidth / resonant_freq) * 100
        
        # Mark bandwidth points
        plt.plot(bandwidth_low, -10, 'g^', markersize=8, label=f'Lower band: {bandwidth_low:.3f} GHz')
        plt.plot(bandwidth_high, -10, 'gv', markersize=8, label=f'Upper band: {bandwidth_high:.3f} GHz')
        
        print(f"Bandwidth (-10 dB): {bandwidth:.3f} GHz")
        print(f"Relative bandwidth: {relative_bw:.2f}%")
    
    # Format plot
    plt.xlabel('Frequency (GHz)', fontsize=12)
    plt.ylabel('S11 (dB)', fontsize=12)
    plt.title(title, fontsize=14)
    plt.grid(True, alpha=0.3)
    plt.legend()
    
    # Set appropriate axis limits
    plt.xlim(min(frequencies), max(frequencies))
    plt.ylim(min(-40, np.min(s11_values) - 5), max(0, np.max(s11_values) + 5))
    
    return plt

def main():
    """Main function to visualize S11 parameters"""
    try:
        print("Starting S11 parameter visualization...")
        
        # Load data from optimized simulation
        data_file = "code_base/classic_microstrip_patch_antenna_recreation/optimized_s11_parameters.csv"
        frequencies, s11_values = load_s11_data(data_file)
        
        print(f"Loaded {len(frequencies)} data points")
        print(f"Frequency range: {frequencies[0]:.3f} - {frequencies[-1]:.3f} GHz")
        print(f"S11 range: {np.min(s11_values):.2f} - {np.max(s11_values):.2f} dB")
        
        # Create and save plot
        plot = create_s11_plot(frequencies, s11_values, 
                              "Microstrip Patch Antenna - S11 vs Frequency (Optimized Design)")
        
        # Save plot
        output_dir = "code_base/classic_microstrip_patch_antenna_recreation"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        plot_path = os.path.join(output_dir, "s11_vs_frequency_plot.png")
        plot.savefig(plot_path, dpi=300, bbox_inches='tight')
        print(f"Plot saved to: {plot_path}")
        
        # Show plot
        plot.show()
        
        # Performance analysis
        min_s11_idx = np.argmin(s11_values)
        resonant_freq = frequencies[min_s11_idx]
        min_s11 = s11_values[min_s11_idx]
        
        print("\n=== PERFORMANCE ANALYSIS ===")
        print(f"Resonant frequency: {resonant_freq:.3f} GHz")
        print(f"Minimum S11: {min_s11:.2f} dB")
        print(f"Target frequency: 2.400 GHz")
        print(f"Frequency error: {abs(resonant_freq - 2.4)/2.4*100:.2f}%")
        
        # VSWR calculation at resonance
        reflection_coeff = 10**(min_s11/20)
        vswr = (1 + abs(reflection_coeff)) / (1 - abs(reflection_coeff))
        print(f"VSWR at resonance: {vswr:.2f}")
        
    except Exception as e:
        print(f"Error in visualization: {str(e)}")
        raise

if __name__ == "__main__":
    main()
