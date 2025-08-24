"""
Simple Microstrip Patch Antenna Simulation
Clean version without any Chinese characters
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
        logging.FileHandler('simulation.log'),
        logging.StreamHandler()
    ]
)

def main():
    """Main function to run microstrip patch antenna simulation"""
    try:
        logging.info("Starting microstrip patch antenna simulation")
        
        # Initialize HFSS session
        logging.info("Initializing HFSS session...")
        hfss = Hfss(version="2023.1", non_graphical=False, new_desktop=True)
        logging.info("HFSS session initialized successfully")
        
        # Set units
        hfss.modeler.model极客_units = "mm"
        logging.info("Set model units to millimeters")
        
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
            thickness=1.6,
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
            frequency=2.4e9,
            patch_width=38.04,
            patch_length=30.0,
            patch_name="Microstrip_Patch"
        )
        
        # Resize the stackup
        stackup.resize_around_element(patch)
        
        # Create air region
        pad_length = [30, 30, 30, 30, 30, 30]
        region = hfss.modeler.create_region(pad_length, is_percentage=False)
        
        # Assign radiation boundary
        logging.info("Setting up radiation boundaries...")
        hfss.assign_radiation_boundary_to_objects(region)
        
        # Create probe feed port
        logging.info("Creating probe feed port...")
        patch.create_probe_port(ground, rel_x_offset=0.3)
        
        # Set up solution configuration
        logging.info("Setting up solution configuration...")
        setup = hfss.create_setup(name="Setup1")
        setup.solution_frequency = "2.4GHz"
        setup.maximum_passes = 15
        setup.minimum_converged_passes = 3
        
        # Create frequency sweep
        sweep = setup.create_frequency_sweep(
            name="Sweep1",
            start_frequency=1.0,
            stop_frequency=4.0,
            num_of_freq_points=101,
            unit="GHz",
            sweep_type="Interpolating"
        )
        
        # Save project
        project_dir = os.path.join(os.getcwd(), "code_base", "classic_microstrip_patch_antenna_recreation")
        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
        
        project_path = os.path.join(project_dir, "microstrip_patch_antenna.aedt")
        hfss.save_project(project_path)
        logging.info(f"Project saved to {project_path}")
        
        # Run simulation
        logging.info("Running simulation...")
        hfss.analyze()
        logging.info("Simulation completed successfully")
        
        # Extract S-parameters
        logging.info("Extracting S-parameters...")
        ports = hfss.excitations
        if not ports:
            raise Exception("No ports found in the design")
        
        port_name = ports[0]
        logging.info(f"Found port: {port_name}")
        
        # Get solution data
        solution_data = hfss.post.get_solution_data(
            expressions=[f"dB(S({port_name},{port_name}))"],
            setup_sweep_name="Setup1 : Sweep1"
        )
        
        if solution_data:
            frequencies = solution_data.primary_sweep_values
            s11_values = solution_data.data_real()
            
            # Export to CSV
            csv_path = os.path.join(project_dir, "s11_parameters.csv")
            with open(csv_path, 'w') as f:
                f.write("Frequency(GHz),S11(dB)\n")
                for freq, s11 in zip(frequencies, s11_values):
                    f.write(f"{freq},{s11}\n")
            
            logging.info(f"S11 parameters exported to {csv_path}")
            
            # Find resonant frequency
            min_s11_idx = np.argmin(s11_values)
            resonant_frequency = frequencies[min_s11_idx]
            min_s11 = s11_values[min_s11_idx]
            
            logging.info(f"Resonant frequency: {resonant_frequency:.3f} GHz")
            logging.info(f"Minimum S11: {min_s11:.2f} dB")
        
        logging.info("Microstrip patch antenna simulation completed successfully!")
        
    except Exception as e:
        logging.error(f"Simulation failed: {str(e)}")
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
