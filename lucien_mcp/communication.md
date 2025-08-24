import os
import logging
import math
import time
from ansys.aedt.core import Hfss

# --- Configuration ---
AEDT_VERSION = "2023.1"
NON_GRAPHICAL = False
PROJECT_NAME = "BowTieAntenna_Optimized"
DESIGN_NAME = "BowTie_Optimization"
WORKING_DIR = os.path.join(os.getcwd(), "bowtie_optimization_simulation")
STATUS_FILE = os.path.join(WORKING_DIR, "status.txt")
RESULTS_DIR = os.path.join(WORKING_DIR, "simulation_results")

# --- Antenna Parameters ---
CENTER_FREQUENCY = 3.0  # GHz (target center frequency)
C0 = 299792458  # Speed of light in m/s

# Optimization parameters (from user instructions)
ARM_LENGTH_INIT = 50.0  # mm (initial value)
ARM_LENGTH_MIN = 40.0   # mm
ARM_LENGTH_MAX = 60.0   # mm

FLARE_ANGLE_INIT = 60.0  # degrees (initial value)
FLARE_ANGLE_MIN = 30.0   # degrees
FLARE_ANGLE_MAX = 90.0   # degrees

GAP_SIZE = 1.0  # mm (fixed gap between arms)
SUBSTRATE_THICKNESS = 1.6  # mm (FR4 substrate)
AIRBOX_OFFSET = 50.0  # mm (padding around antenna)

def update_status(message):
    """Updates the status file with the current message."""
    with open(STATUS_FILE, "w") as f:
        f.write(message)
    logging.info(message)

def calculate_arm_width(arm_length, flare_angle_deg):
    """Calculate arm width based on arm length and flare angle."""
    flare_angle_rad = math.radians(flare_angle_deg)
    return 2 * arm_length * math.tan(flare_angle_rad / 2)

def create_bowtie_geometry(hfss, arm_length, flare_angle_deg, gap):
    """Create bow-tie antenna geometry with given parameters."""
    # Calculate arm width from flare angle
    arm_width = calculate_arm_width(arm_length, flare_angle_deg)
    
    # Create bow-tie arms as covered polylines
    arm1 = hfss.modeler.create_polyline(
        [[-gap / 2, 0, 0], [-arm_length, arm_width / 2, 0], [-arm_length, -arm_width / 2, 0], [-gap / 2, 0, 0]],
        name="arm1",
        cover_surface=True
    )
    arm2 = hfss.modeler.create_polyline(
        [[gap / 2, 0, 0], [arm_length, arm_width / 2, 0], [arm_length, -arm_width / 2, 0], [gap / 2, 0, 0]],
        name="arm2",
        cover_surface=True
    )
    
    # Create a rectangle sheet for the lumped port
    port_height = arm_width / 4  # Port height proportional to arm width
    port_sheet = hfss.modeler.create_rectangle(
        cs_plane="XY",
        position=[-gap / 2, -port_height / 2, 0],
        dimension_list=[gap, port_height],
        name="port_sheet"
    )
    
    # Unite arms and port sheet into a single object and assign material
    hfss.modeler.unite([arm1, arm2, port_sheet], name="bowtie")
    hfss.modeler["bowtie"].material_name = "pec"
    
    return arm_width, port_height

def setup_optimization(hfss):
    """Set up optimization for bandwidth maximization."""
    update_status("Setting up optimization...")
    
    # Create optimization setup
    optimization = hfss.optimizations.add(
        name="Bandwidth_Optimization",
        optimization_type="PatternSearch"
    )
    
    # Add variables with ranges
    optimization.add_variable("arm_length", ARM_LENGTH_MIN, ARM_LENGTH_MAX, ARM_LENGTH_INIT)
    optimization.add_variable("flare_angle", FLARE_ANGLE_MIN, FLARE_ANGLE_MAX, FLARE_ANGLE_INIT)
    
    # Add goal: maximize bandwidth (minimize return loss below -10dB)
    # We'll use a calculation that finds the frequency range where S11 < -10dB
    optimization.add_goal(
        calculation="dB(S(LumpedPort,LumpedPort))",
        ranges={"Freq": ("1GHz", "5GHz")},
        condition="Minimize",  # We want to minimize the return loss (make it more negative)
        target_value=-10,      # Target -10dB threshold
        importance=1.0
    )
    
    # Additional goal: center frequency around 3GHz
    optimization.add_goal(
        calculation="dB(S(LumpedPort,LumpedPort))",
        ranges={"Freq": "3GHz"},
        condition="Minimize",
        target_value=-20,      # Target better match at center frequency
        importance=0.5
    )
    
    # Set optimization parameters
    optimization.props["MaxIter"] = 20
    optimization.props["MaxFunc"] = 50
    optimization.props["Tolerance"] = 0.01
    
    return optimization

def main():
    """Main function to run the bow-tie antenna optimization."""
    # Create working and results directories
    if not os.path.exists(WORKING_DIR):
        os.makedirs(WORKING_DIR)
    if not os.path.exists(RESULTS_DIR):
        os.makedirs(RESULTS_DIR)
    
    # Setup logging
    log_file = os.path.join(WORKING_DIR, "simulation.log")
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[logging.FileHandler(log_file), logging.StreamHandler()]
    )
    
    update_status("STARTING_BOWTIE_OPTIMIZATION")
    hfss = None
    
    try:
        update_status("Launching AEDT with Terminal solution type...")
        hfss = Hfss(
            version=AEDT_VERSION, 
            non_graphical=NON_GRAPHICAL, 
            new_desktop=True, 
            project=PROJECT_NAME, 
            design=DESIGN_NAME,
            solution_type="Terminal"
        )
        hfss.modeler.model_units = "mm"
        
        # Define optimization variables
        hfss["arm_length"] = f"{ARM_LENGTH_INIT}mm"
        hfss["flare_angle"] = f"{FLARE_ANGLE_INIT}deg"
        
        update_status("Creating bow-tie geometry...")
        arm_width, port_height = create_bowtie_geometry(hfss, ARM_LENGTH_INIT, FLARE_ANGLE_INIT, GAP_SIZE)
        
        update_status("Creating excitation...")
        # Assign lumped port to the sheet
        port = hfss.lumped_port(
            assignment="port_sheet",
            impedance=50,
            name="LumpedPort",
            integration_line=[[0, -port_height / 2, 0], [0, port_height / 2, 0]],
            renormalize=True
        )
        
        update_status("Creating radiation boundary...")
        # Create air region for radiation boundary
        hfss.modeler.create_air_region(
            x_pos=AIRBOX_OFFSET, y_pos=AIRBOX_OFFSET, z_pos=AIRBOX_OFFSET,
            x_neg=AIRBOX_OFFSET, y_neg=AIRBOX_OFFSET, z_neg=AIRBOX_OFFSET,
        )
        
        update_status("Adding solution setup...")
        setup = hfss.create_setup(name="Setup1", setuptype="HFSSDriven")
        setup.props["Frequency"] = f"{CENTER_FREQUENCY}GHz"
        setup.props["MaximumPasses"] = 15
        setup.props["MinimumConvergedPasses"] = 3
        setup.update()
        
        update_status("Adding frequency sweep...")
        sweep = setup.add_sweep(name="Sweep1", setuptype="Interpolating")
        sweep.props["StartValue"] = "1GHz"
        sweep.props["StopValue"] = "5GHz"
        sweep.props["StepSize"] = "0.05GHz"
        sweep.update()
        
        # Setup optimization
        optimization = setup_optimization(hfss)
        
        update_status("Saving project...")
        project_path = os.path.join(WORKING_DIR, f"{PROJECT_NAME}.aedt")
        hfss.save_project(project_path)
        
        update_status("Starting optimization analysis...")
        # Run optimization asynchronously
        optimization.analyze()
        
        # Monitor optimization progress
        while optimization.get_status() == "Running":
            update_status(f"OPTIMIZATION_RUNNING - Iteration: {optimization.get_current_iteration()}")
            time.sleep(10)  # Check every 10 seconds
        
        # Get optimization results
        if optimization.get_status() == "Completed":
            update_status("OPTIMIZATION_COMPLETED")
            
            # Get optimized parameters
            optimized_arm_length = optimization.get_variable_value("arm_length")
            optimized_flare_angle = optimization.get_variable_value("flare_angle")
            
            # Save final dimensions
            dimensions_file = os.path.join(RESULTS_DIR, "final_dimensions.txt")
            with open(dimensions_file, "w") as f:
                f.write(f"Optimized Arm Length: {optimized_arm_length} mm\n")
                f.write(f"Optimized Flare Angle: {optimized_flare_angle} degrees\n")
                f.write(f"Gap Size: {GAP_SIZE} mm\n")
            
            update_status("Creating final reports...")
            # Create S-parameter report
            report_name = "S_Parameter_Plot"
            s_param_expression = "dB(S(LumpedPort,LumpedPort))"
            hfss.post.create_report(
                expressions=s_param_expression,
                plot_name=report_name
            )
            
            # Export S-parameters
            csv_path = os.path.join(RESULTS_DIR, "s_parameters.csv")
            hfss.post.export_report_to_csv(report_name, csv_path)
            
            # Export optimization results
            opt_results_path = os.path.join(RESULTS_DIR, "optimization_results.csv")
            optimization.export_results_to_csv(opt_results_path)
            
            update_status("COMPLETED")
            
        else:
            update_status(f"OPTIMIZATION_FAILED: {optimization.get_status()}")
            
    except Exception as e:
        logging.error(f"An error occurred: {e}")
        update_status(f"ERROR: {str(e)}")
        
    finally:
        if hfss:
            hfss.release_desktop(close_projects=True, close_desktop=True)
            logging.info("AEDT released.")

if __name__ == "__main__":
    main()
