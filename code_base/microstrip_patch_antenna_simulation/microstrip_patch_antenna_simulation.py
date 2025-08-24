"""
Microstrip Patch Antenna Simulation Script
This script creates and simulates a typical microstrip patch antenna in HFSS using PyAEDT,
including excitation, boundary conditions, solution setup, frequency sweep, and result extraction.
"""

import os
import logging
import csv
from ansys.aedt.core import Hfss
from ansys.aedt.core.modeler.advanced_cad.stackup_3d import Stackup3D

# Configure logging
logging.basicConfig(
    filename='antenna_simulation.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def create_and_simulate_microstrip_patch_antenna():
    """Create and simulate a typical microstrip patch antenna design in HFSS"""
    hfss = None
    try:
        # Initialize HFSS session
        logging.info("Initializing HFSS session...")
        hfss = Hfss(version="2023.1", non_graphical=False, new_desktop=True)
        logging.info("HFSS session initialized successfully")
        
        # Set units
        hfss.modeler.model_units = "mm"
        
        # Create stackup for microstrip patch antenna
        logging.info("Creating stackup for patch antenna...")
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
            thickness=1.6,  # Standard FR4 thickness
            material="FR4_epoxy"
        )
        
        # Add signal layer
        signal = stackup.add_signal_layer(
            "signal", 
            material="copper", 
            thickness=0.035, 
            fill_material="air"
        )
        
        # Create patch antenna (resonant at ~2.4 GHz)
        # Dimensions calculated for 2.4 GHz operation on FR4 substrate
        logging.info("Creating patch antenna element...")
        patch = signal.add_patch(
            patch_length=32.0,  # Length in mm
            patch_width=40.0,   # Width in mm
            patch_name="Patch_Antenna",
            frequency=2.4e9     # 2.4 GHz
        )
        
        # Resize the stackup around the patch element
        stackup.resize_around_element(patch)
        
        # Create air region around the antenna
        logging.info("Creating air region...")
        pad_length = [20, 20, 20, 20, 20, 20]  # Air bounding box buffer in mm
        region = hfss.modeler.create_region(pad_length, is_percentage=False)
        
        # Assign radiation boundary to the air region
        logging.info("Setting up radiation boundaries...")
        hfss.assign_radiation_boundary_to_objects(region)
        
        # Create probe feed port
        logging.info("Creating probe feed port...")
        patch.create_probe_port(ground, rel_x_offset=0.3)
        
        # Set up solution configuration
        logging.info("Setting up solution configuration...")
        setup = hfss.create_setup(name="Patch_Antenna_Setup")
        setup.solution_frequency = "2.4GHz"
        setup.maximum_passes = 10
        setup.minimum_converged_passes = 2
        
        # Create frequency sweep
        logging.info("Creating frequency sweep...")
        sweep = setup.create_frequency_sweep(
            name="Sweep1",
            start_frequency=1.5,
            stop_frequency=3.5,
            num_of_freq_points=21,  # 21 points from 1.5 to 3.5 GHz
            unit="GHz",
            sweep_type="Discrete"
        )
        
        # Save the project
        project_dir = os.path.join(os.getcwd(), "microstrip_patch_antenna_simulation")
        project_path = os.path.join(project_dir, "microstrip_patch_antenna.aedt")
        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
        hfss.save_project(project_path)
        logging.info(f"Project saved to {project_path}")
        
        # Validate the design
        logging.info("Validating the design...")
        validation_result = hfss.validate_full_design()
        
        if isinstance(validation_result, bool):
            if validation_result:
                logging.info("Design validation passed.")
            else:
                logging.warning("Design validation failed.")
        elif isinstance(validation_result, (tuple, list)) and len(validation_result) == 2:
            errors, passed = validation_result
            if passed:
                logging.info("Design validation passed.")
            else:
                logging.warning("Design validation failed with errors:")
                for error in errors:
                    logging.warning(f" - {error}")
        else:
            logging.warning(f"Unexpected validation result: {validation_result}")
        
        # Run simulation
        logging.info("Running simulation...")
        hfss.analyze()
        logging.info("Simulation completed successfully.")
        
        # Extract S-parameters (S11)
        logging.info("Extracting S-parameters...")
        try:
            # Get the port name
            ports = hfss.excitations
            if not ports:
                raise Exception("No ports found in the design")
            port_name = ports[0]  # Get the first port
            logging.info(f"Found port: {port_name}")
            
            # Create report for S11 parameter
            report = hfss.post.create_report(
                expressions=[f"dB(S({port_name},{port_name}))"],  # S11 in dB
                report_category="Modal Solution Data",
                plot_type="Rectangular Plot",
                plot_name="S11_Plot"
            )
            
            # Export to CSV
            csv_path = os.path.join(project_dir, "s_parameters.csv")
            hfss.post.export_report_to_csv(csv_path, "S11_Plot")
            logging.info(f"S-parameters exported to {csv_path}")
            
            # Export the plot as an image
            image_path = os.path.join(project_dir, "s11_plot.jpg")
            hfss.post.export_report_to_jpg(image_path, "S11_Plot")
            logging.info(f"S11 plot exported to {image_path}")
            
        except Exception as e:
            logging.error(f"Error extracting S-parameters: {str(e)}")
            raise
        
        logging.info("Microstrip patch antenna simulation completed successfully.")
        return hfss, project_path
        
    except Exception as e:
        logging.error(f"Error in patch antenna simulation: {str(e)}")
        raise
        return None, None

if __name__ == "__main__":
    hfss_instance = None
    try:
        hfss_instance, project_path = create_and_simulate_microstrip_patch_antenna()
        print(f"Microstrip patch antenna simulation completed. Project saved to: {project_path}")
        print("S-parameters and plots have been exported.")
        
    except Exception as e:
        print(f"Error occurred: {str(e)}")
        
    finally:
        # Release desktop session
        if hfss_instance:
            try:
                hfss_instance.release_desktop()
                logging.info("HFSS session released.")
            except Exception as e:
                logging.error(f"Error releasing HFSS session: {str(e)}")
