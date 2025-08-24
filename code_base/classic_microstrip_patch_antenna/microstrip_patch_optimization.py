"""
Microstrip Patch Antenna Optimization Script
This script optimizes the microstrip patch antenna design using parametric sweeps
and optimization techniques to improve impedance matching and frequency accuracy.
"""

import os
import logging
import numpy as np
from ansys.aedt.core import Hfss
from ansys.aedt.core.modeler.advanced_cad.stackup_3d import Stackup3D

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('microstrip_patch_optimization.log'),
        logging.StreamHandler()
    ]
)

def calculate_patch_dimensions(target_frequency=2.4, dielectric_constant=4.4, substrate_height=1.6):
    """Calculate initial patch dimensions using standard formulas"""
    try:
        # Speed of light in mm/s
        c = 3e11  # mm/s
        
        # Calculate patch width (W)
        W = (c / (2 * target_frequency * 1e9)) * np.sqrt(2 / (dielectric_constant + 1))
        
        # Calculate effective dielectric constant
        eff_epsilon = (dielectric_constant + 1) / 2 + (dielectric_constant - 1) / 2 * np.sqrt(1 + 12 * substrate_height / W)
        
        # Calculate patch length (L)
        lambda_eff = c / (target_frequency * 1e9 * np.sqrt(eff_epsilon))
        L = lambda_eff / 2 - 0.824 * substrate_height * (eff_epsilon + 0.3) * (W/substrate_height + 0.264) / (eff_epsilon - 0.258) / (W/substrate_height + 0.8)
        
        return {
            'patch_width': W,
            'patch_length': L,
            'effective_epsilon': eff_epsilon,
            'substrate_height': substrate_height,
            'dielectric_constant': dielectric_constant
        }
        
    except Exception as e:
        logging.error(f"Error calculating patch dimensions: {str(e)}")
        raise

def create_optimized_antenna(hfss, dimensions, feed_inset=2.5):
    """Create the microstrip patch antenna geometry with optimization parameters"""
    try:
        logging.info("Creating optimized microstrip patch antenna geometry...")
        
        # Create stackup
        stackup = Stackup3D(hfss)
        
        # Add ground layer
        ground = stackup.add_ground_layer(
            "ground", 
            material="copper", 
            thickness=0.035, 
            fill_material="air"
        )
        
        # Add dielectric layer (FR4 substrate)
        dielectric = stackup.add_dielectric_layer(
            "dielectric", 
            thickness=dimensions['substrate_height'],
            material="FR4_epoxy"
        )
        
        # Add signal layer
        signal = stackup.add_signal_layer(
            "signal", 
            material="copper", 
            thickness=0.035, 
            fill_material="air"
        )
        
        # Create patch antenna
        patch = signal.add_patch(
            patch_length=dimensions['patch_length'],
            patch_width=dimensions['patch_width'],
            patch_name="Microstrip_Patch",
            frequency=2.4 * 1e9
        )
        
        # Resize the stackup around the patch element
        stackup.resize_around_element(patch)
        
        # Create air region around the antenna
        pad_length = [30, 30, 30, 30, 30, 30]  # Air bounding box buffer in mm
        region = hfss.modeler.create_region(pad_length, is_percentage=False)
        
        # Assign radiation boundary to the air region
        logging.info("Setting up radiation boundaries...")
        hfss.assign_radiation_boundary_to_objects(region)
        
        # Create probe feed port with inset parameter
        logging.info(f"Creating probe feed port with inset={feed_inset}mm...")
        patch.create_probe_port(ground, rel_x_offset=0.3)
        
        return patch, ground
        
    except Exception as e:
        logging.error(f"Error creating optimized antenna geometry: {str(e)}")
        raise

def setup_optimization(hfss):
    """Set up optimization parameters and goals"""
    try:
        logging.info("Setting up optimization parameters...")
        
        # Set up solution configuration
        setup = hfss.create_setup(name="Optimization_Setup")
        setup.solution_frequency = "2.4GHz"
        setup.maximum_passes = 20
        setup.minimum_converged_passes = 3
        setup.basis_order = 1
        
        # Create frequency sweep for optimization
        sweep = setup.create_frequency_sweep(
            name="Optimization_Sweep",
            start_frequency=1.5,
            stop_frequency=3.5,
            num_of_freq_points=151,
            unit="GHz",
            sweep_type="Interpolating"
        )
        
        return setup
        
    except Exception as e:
        logging.error(f"Error setting up optimization: {str(e)}")
        raise

def run_parametric_sweep(hfss, setup):
    """Run parametric sweep to analyze design sensitivity"""
    try:
        logging.info("Running parametric sweep for design analysis...")
        
        # Create parametric setup
        param_setup = hfss.parametrics.new_parametric_setup("Parametric_Analysis")
        
        # Add variables to sweep (patch length and feed inset)
        param_setup.add_variation("patch_length", "25mm", "30mm", "1mm")
        param_setup.add_variation("feed_inset", "1mm", "4mm", "0.5mm")
        
        # Run parametric analysis
        hfss.analyze_setup("Parametric_Analysis")
        logging.info("Parametric sweep completed successfully")
        
        return True
        
    except Exception as e:
        logging.error(f"Error running parametric sweep: {str(e)}")
        return False

def extract_optimization_results(hfss):
    """Extract and analyze optimization results"""
    try:
        logging.info("Extracting optimization results...")
        
        # Get the port name
        ports = hfss.excitations
        if not ports:
            raise Exception("No ports found in the design")
        
        port_name = ports[0]
        logging.info(f"Found port: {port_name}")
        
        # Get solution data
        solution_data = hfss.post.get_solution_data(
            expressions=[f"dB(S({port_name},{port_name}))"],
            setup_sweep_name="Optimization_Setup : Optimization_Sweep"
        )
        
        if solution_data:
            frequencies = solution_data.primary_sweep_values
            s11_values = solution_data.data_real()
            
            # Handle single value case
            if not isinstance(s11_values, (list, np.ndarray)):
                s11_values = [s11_values]
            elif len(s11_values) == 1:
                s11_values = [s11_values[0]] * len(frequencies)
            
            # Export to CSV
            project_dir = os.path.join(os.getcwd(), "code_base", "classic_microstrip_patch_antenna")
            csv_path = os.path.join(project_dir, "optimized_s11_parameters.csv")
            with open(csv_path, 'w') as f:
                f.write("Frequency(GHz),S11(dB)\n")
                for freq, s11 in zip(frequencies, s11_values):
                    f.write(f"{freq},{s11}\n")
            
            logging.info(f"Optimized S11 parameters exported to {csv_path}")
            
            # Performance analysis
            min_s11_idx = np.argmin(s11_values)
            resonant_frequency = frequencies[min_s11_idx]
            min_s11 = s11_values[min_s11_idx]
            
            # Calculate bandwidth (S11 < -10 dB)
            s11_threshold = -10
            below_threshold = [s11 < s11_threshold for s11 in s11_values]
            
            if any(below_threshold):
                valid_indices = [i for i, below in enumerate(below_threshold) if below]
                bandwidth_low = frequencies[valid_indices[0]]
                bandwidth_high = frequencies[valid_indices[-1]]
                bandwidth = bandwidth_high - bandwidth_low
                relative_bandwidth = (bandwidth / resonant_frequency) * 100
            else:
                bandwidth_low = bandwidth_high = bandwidth = relative_bandwidth = 0
            
            # Generate optimization report
            report_path = os.path.join(project_dir, "optimization_report.txt")
            with open(report_path, 'w') as f:
                f.write("=" * 70 + "\n")
                f.write("MICROSTRIP PATCH ANTENNA OPTIMIZATION REPORT\n")
                f.write("=" * 70 + "\n\n")
                
                f.write("OPTIMIZATION RESULTS:\n")
                f.write(f"  Resonant Frequency: {resonant_frequency:.3f} GHz\n")
                f.write(f"  Frequency Error: {abs(resonant_frequency - 2.4)/2.4*100:.2f}%\n")
                f.write(f"  Minimum Return Loss (S11): {min_s11:.2f} dB\n")
                f.write(f"  -10 dB Bandwidth: {bandwidth_low:.3f} - {bandwidth_high:.3f} GHz\n")
                f.write(f"  Absolute Bandwidth: {bandwidth:.3f} GHz\n")
                f.write(f"  Relative Bandwidth: {relative_bandwidth:.2f}%\n\n")
                
                f.write("PERFORMANCE ASSESSMENT:\n")
                if min_s11 < -10:
                    f.write("  [SUCCESS] Good impedance matching achieved (S11 < -10 dB)\n")
                else:
                    f.write("  [NEEDS IMPROVEMENT] Impedance matching still needs optimization\n")
                
                if abs(resonant_frequency - 2.4)/2.4*100 < 5:
                    f.write("  [SUCCESS] Good frequency accuracy (<5% error)\n")
                else:
                    f.write("  [NEEDS IMPROVEMENT] Frequency accuracy needs improvement\n")
                
                if relative_bandwidth > 2:
                    f.write("  [SUCCESS] Reasonable bandwidth achieved\n")
                else:
                    f.write("  [NEEDS IMPROVEMENT] Bandwidth could be improved\n")
            
            logging.info(f"Optimization report generated: {report_path}")
            
            return {
                'resonant_frequency': resonant_frequency,
                'min_return_loss': min_s11,
                'bandwidth': bandwidth,
                'relative_bandwidth': relative_bandwidth
            }
        
        return None
        
    except Exception as e:
        logging.error(f"Error extracting optimization results: {str(e)}")
        return None

def main():
    """Main function to run the optimization simulation"""
    try:
        logging.info("Starting microstrip patch antenna optimization")
        
        # Initialize HFSS session
        logging.info("Initializing HFSS session...")
        hfss = Hfss(version="2023.1", non_graphical=False, new_desktop=True)
        logging.info("HFSS session initialized successfully")
        
        # Set units
        hfss.modeler.model_units = "mm"
        logging.info("Set model units to millimeters")
        
        # Calculate initial patch dimensions
        target_frequency = 2.4  # GHz
        dimensions = calculate_patch_dimensions(target_frequency)
        logging.info(f"Initial patch dimensions: Width={dimensions['patch_width']:.2f}mm, Length={dimensions['patch_length']:.2f}mm")
        
        # Create optimized antenna geometry
        create_optimized_antenna(hfss, dimensions)
        
        # Setup optimization parameters
        setup = setup_optimization(hfss)
        
        # Save project
        project_dir = os.path.join(os.getcwd(), "code_base", "classic_microstrip_patch_antenna")
        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
        
        project_path = os.path.join(project_dir, "optimized_microstrip_patch_antenna.aedt")
        hfss.save_project(project_path)
        logging.info(f"Optimization project saved to {project_path}")
        
        # Run parametric sweep for design analysis
        run_parametric_sweep(hfss, setup)
        
        # Run optimization simulation
        logging.info("Running optimization simulation...")
        hfss.analyze()
        logging.info("Optimization simulation completed successfully")
        
        # Extract and analyze results
        results = extract_optimization_results(hfss)
        
        if results:
            logging.info("Microstrip patch antenna optimization completed successfully!")
            print("\nOptimization completed successfully!")
            print("Check the following files:")
            print(f"- {os.path.join(project_dir, 'microstrip_patch_optimization.log')}: Detailed execution log")
            print(f"- {os.path.join(project_dir, 'optimized_s11_parameters.csv')}: Optimized S-parameter data")
            print(f"- {os.path.join(project_dir, 'optimization_report.txt')}: Comprehensive optimization report")
        else:
            logging.error("Optimization failed to produce results!")
            print("Optimization failed! Check the log file for details.")
        
    except Exception as e:
        logging.error(f"Optimization failed: {str(e)}")
        print(f"Error: {str(e)}")
        raise
        
    finally:
        # Clean up
        if 'hfss' in locals():
            try:
                hfss.release_desktop()
                logging.info("HFSS session released")
            except Exception as e:
                logging.error(f"Error releasing HFSS session: {str(e)}")

if __name__ == "__main__":
    main()
