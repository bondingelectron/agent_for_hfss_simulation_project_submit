"""
S-Parameter Visualization Script
This script creates professional visualizations of S11 vs frequency
from the microstrip patch antenna simulation data.
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

def load_s11_data(file_path):
    """Load S11 data from CSV file"""
    try:
        df = pd.read_csv(file_path)
        # Convert frequency strings to numeric values (remove 'GHz' suffix)
        frequencies = df['Frequency(GHz)'].str.replace('GHz', '').astype(float).values
        s11_values = df['S11(dB)'].values
        return frequencies, s11_values
    except Exception as e:
        print(f"Error loading data from {file_path}: {str(e)}")
        return None, None

def create_s11_plot(frequencies, s11_values, title_suffix=""):
    """Create a professional S11 vs frequency plot"""
    # Find key performance points
    min_s11_index = np.argmin(s11_values)
    resonant_frequency = frequencies[min_s11_index]
    min_s11_value = s11_values[min_s11_index]
    
    # Create the plot
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Plot the main S11 curve
    ax.plot(frequencies, s11_values, label='S11', color='blue', linewidth=2.5)
    
    # Add -10 dB threshold line
    ax.axhline(y=-10, color='red', linestyle='--', linewidth=2, 
               label='-10 dB Matching Threshold', alpha=0.8)
    
    # Mark and annotate the resonance point
    ax.plot(resonant_frequency, min_s11_value, 'g*', markersize=15, 
            label='Resonance Point', markeredgecolor='black', markeredgewidth=1)
    
    annotation_text = f'Resonance: {resonant_frequency:.3f} GHz\nReturn Loss: {min_s11_value:.2f} dB'
    ax.annotate(annotation_text,
                xy=(resonant_frequency, min_s11_value),
                xytext=(resonant_frequency + 0.1, min_s11_value - 5),
                arrowprops=dict(facecolor='black', shrink=0.05, width=1.5, headwidth=10),
                fontsize=11,
                bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="black", lw=1.5, alpha=0.9))
    
    # Professional formatting
    ax.set_title(f'Microstrip Patch Antenna - S11 vs Frequency {title_suffix}', 
                 fontsize=16, fontweight='bold', pad=20)
    ax.set_xlabel('Frequency (GHz)', fontsize=14, fontweight='bold')
    ax.set_ylabel('Return Loss S11 (dB)', fontsize=14, fontweight='bold')
    
    # Add grid
    ax.grid(True, which='both', linestyle=':', linewidth=0.7, alpha=0.7)
    ax.grid(True, which='major', linestyle='-', linewidth=0.8, alpha=0.5)
    
    # Set axis limits for better focus
    ax.set_ylim(max(s11_values) + 5, min(s11_values) - 5)
    ax.set_xlim(min(frequencies), max(frequencies))
    
    # Add legend
    ax.legend(fontsize=12, loc='upper right')
    
    # Add performance summary text box
    performance_text = f'Performance Summary:\n• Resonant Frequency: {resonant_frequency:.3f} GHz\n• Minimum S11: {min_s11_value:.2f} dB\n• Frequency Error: {abs(resonant_frequency - 2.4)/2.4*100:.2f}%'
    ax.text(0.02, 0.98, performance_text, transform=ax.transAxes, fontsize=11,
            verticalalignment='top', bbox=dict(boxstyle="round,pad=0.5", fc="lightyellow", 
            ec="orange", lw=1, alpha=0.8))
    
    # Make the plot layout tidy
    plt.tight_layout()
    
    return fig, ax

def main():
    """Main function to create S11 visualizations"""
    project_dir = os.path.join(os.getcwd(), "code_base", "classic_microstrip_patch_antenna")
    
    # Load initial simulation data
    initial_csv = os.path.join(project_dir, "s11_parameters.csv")
    if os.path.exists(initial_csv):
        print("Loading initial simulation data...")
        freq_initial, s11_initial = load_s11_data(initial_csv)
        
        if freq_initial is not None and s11_initial is not None:
            # Create initial simulation plot
            fig1, _ = create_s11_plot(freq_initial, s11_initial, "(Initial Simulation)")
            plt.savefig(os.path.join(project_dir, "s11_plot_initial.png"), dpi=300, bbox_inches='tight')
            print("Initial simulation plot saved: s11_plot_initial.png")
            plt.close(fig1)
    
    # Load optimized simulation data
    optimized_csv = os.path.join(project_dir, "optimized_s11_parameters.csv")
    if os.path.exists(optimized_csv):
        print("Loading optimized simulation data...")
        freq_optimized, s11_optimized = load_s11_data(optimized_csv)
        
        if freq_optimized is not None and s11_optimized is not None:
            # Create optimized simulation plot
            fig2, _ = create_s11_plot(freq_optimized, s11_optimized, "(Optimized Simulation)")
            plt.savefig(os.path.join(project_dir, "s11_plot_optimized.png"), dpi=300, bbox_inches='tight')
            print("Optimized simulation plot saved: s11_plot_optimized.png")
            plt.close(fig2)
    
    # Create comparison plot if both datasets exist
    if (freq_initial is not None and s11_initial is not None and 
        freq_optimized is not None and s11_optimized is not None):
        
        print("Creating comparison plot...")
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # Plot both curves
        ax.plot(freq_initial, s11_initial, label='Initial Design', color='blue', linewidth=2.5, alpha=0.8)
        ax.plot(freq_optimized, s11_optimized, label='Optimized Design', color='green', linewidth=2.5, alpha=0.8)
        
        # Add -10 dB threshold line
        ax.axhline(y=-10, color='red', linestyle='--', linewidth=2, 
                   label='-10 dB Matching Threshold', alpha=0.8)
        
        # Professional formatting
        ax.set_title('Microstrip Patch Antenna - S11 Comparison: Initial vs Optimized', 
                     fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Frequency (GHz)', fontsize=14, fontweight='bold')
        ax.set_ylabel('Return Loss S11 (dB)', fontsize=14, fontweight='bold')
        
        # Add grid
        ax.grid(True, which='both', linestyle=':', linewidth=0.7, alpha=0.7)
        
        # Set axis limits
        all_s11 = np.concatenate([s11_initial, s11_optimized])
        ax.set_ylim(max(all_s11) + 5, min(all_s11) - 5)
        ax.set_xlim(min(min(freq_initial), min(freq_optimized)), 
                    max(max(freq_initial), max(freq_optimized)))
        
        # Add legend
        ax.legend(fontsize=12, loc='upper right')
        
        plt.tight_layout()
        plt.savefig(os.path.join(project_dir, "s11_comparison_plot.png"), dpi=300, bbox_inches='tight')
        print("Comparison plot saved: s11_comparison_plot.png")
        plt.close(fig)
    
    print("All visualizations completed successfully!")
    print("Check the generated PNG files in the project directory.")

if __name__ == "__main__":
    main()
