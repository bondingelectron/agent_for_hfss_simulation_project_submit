import pyaedt
from pyaedt import Hfss
import os
import logging

# Configure logging
class SimulationLogger:
    def __init__(self, log_file='simulation.log'):
        self.log_file = log_file
        # Ensure directory exists
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        logging.basicConfig(
            filename=log_file,
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        
    def log(self, message, level='info'):
        if level == 'info':
            logging.info(message)
        elif level == 'error':
            logging.error(message)

try:
    # Initialize logger with path in project folder
    log_path = os.path.join(os.getcwd(), 'code_base', 'circular_patch_2GHz_FR4', 'simulation.log')
    logger = SimulationLogger(log_file=log_path)
    logger.log("Starting circularly polarized microstrip antenna simulation")

    # Initialize HFSS
    logger.log("Connecting to HFSS...")
    hfss = Hfss(
        version="2023.1",
        non_graphical=False,
        new_desktop=True
    )
    
    # Set units to mm (default for AEDT 2023 R1)
    hfss.modeler.model_units = 'mm'
    logger.log("Units set to mm")

    # Design parameters
    freq = 2e9  # 2 GHz
    eps_r = 4.4  # FR4 relative permittivity
    substrate_thickness = 1.6  # mm (standard FR4 thickness)
    ground_size = 100  # mm (10x10 cm ground plane)
    
    # Calculate patch dimensions for 2GHz
    c = 3e8  # m/s
    lambda_0 = c / freq
    eps_eff = (eps_r + 1) / 2
    lambda_g = lambda_0 / (eps_eff ** 0.5)
    L = (lambda_g / 2) * 1000  # Convert to mm
    W = (c / (2 * freq)) * (2 / (eps_r + 1)) ** 0.5 * 1000  # mm
    
    # Add perturbation for circular polarization (5% difference)
    L = L * 1.025
    W = W * 0.975
    logger.log(f"Patch dimensions: L={L:.2f}mm, W={W:.2f}mm")

    # Create ground plane (PEC)
    logger.log("Creating ground plane...")
    ground = hfss.modeler.create_rectangle(
        orientation=0,  # XY plane
        origin=[-ground_size/2, -ground_size/2, 0],
        sizes=[ground_size, ground_size],
        name="Ground",
        material="copper",
        is_covered=True
    )
    if not ground:
        raise Exception("Failed to create ground plane")

    # Create substrate (FR4)
    logger.log("Creating FR4 substrate...")
    if "FR4_epoxy" not in hfss.materials.material_keys:
        hfss.materials.add_material(
            "FR4_epoxy",
            {
                "dielectric_constant": 4.4,
                "loss_tangent": 0.02
            }
        )
    substrate = hfss.modeler.create_box(
        origin=[-ground_size/2, -ground_size/2, 0],
        sizes=[ground_size, ground_size, substrate_thickness],
        name="Substrate",
        material="FR4_epoxy"
    )
    if not substrate:
        raise Exception("Failed to create substrate")

    # Create patch (PEC)
    logger.log("Creating patch...")
    patch = hfss.modeler.create_rectangle(
        orientation=0,
        origin=[-L/2, -W/2, substrate_thickness],
        sizes=[L, W],
        name="Patch",
        material="copper",
        is_covered=True
    )
    if not patch:
        raise Exception("Failed to create patch")

    # Create feed port for circular polarization
    logger.log("Creating feed port...")
    # Calculate feed position (along diagonal)
    feed_offset = 0.19 * min(L, W)
    port_size = 1.0  # mm
    
    # Create small rectangle on patch for port
    port_patch = hfss.modeler.create_rectangle(
        orientation=0,
        origin=[feed_offset - port_size/2, feed_offset - port_size/2, substrate_thickness],
        sizes=[port_size, port_size],
        name="Port_Patch",
        material="copper",
        is_covered=True
    )
    
    # Create small rectangle on ground for port
    port_ground = hfss.modeler.create_rectangle(
        orientation=0,
        origin=[feed_offset - port_size/2, feed_offset - port_size/2, 0],
        sizes=[port_size, port_size],
        name="Port_Ground",
        material="copper",
        is_covered=True
    )

    # Create lumped port between port rectangles
    port = hfss.create_lumped_rlc_between_objects(
        assignment=port_patch.name,
        reference=port_ground.name,
        start_direction=2,  # ZNeg
        name="LumpedPort_1",
        rlc_type="Parallel",
        resistance=50,
        is_boundary_on_plane=True
    )
    if not port:
        raise Exception("Failed to create lumped port")

    # Set up radiation boundary
    logger.log("Creating open region...")
    hfss.create_open_region()

    # Add mesh refinement
    logger.log("Adding mesh refinement...")
    hfss.mesh.assign_length_mesh(
        objects=["Patch", "Substrate", "Port_Patch"],
        name="Mesh_Antenna",
        maxlength="0.5mm",
        maxelauto=20000
    )

    # Create setup
    logger.log("Creating simulation setup...")
    setup = hfss.create_setup()
    setup.props["Frequency"] = "2GHz"
    setup.props["MaxPasses"] = 12
    setup.props["MinPasses"] = 4
    setup.props["MinConvergedPasses"] = 4
    setup.update()

    # Create far field setup for axial ratio
    logger.log("Creating far field setup...")
    ff_setup = hfss.create_setup(name="FarFieldSetup")
    ff_setup.props["Frequency"] = "2GHz"
    ff_setup.props["SweepCount"] = 1
    ff_setup.update()

    # Solve
    logger.log("Starting simulation...")
    if not hfss.analyze_setup(setup.name):
        raise Exception("Simulation failed")

    # Generate reports
    logger.log("Generating reports...")
    results_folder = os.path.join(hfss.project_path, "results")
    os.makedirs(results_folder, exist_ok=True)

    # S-parameters
    s11 = hfss.post.get_solution_data("dB(S(1,1))", "Modal Solution Data")
    s11.plot(plot_name="S11", show=False, save_path=os.path.join(results_folder, "S11.png"))

    # Axial ratio
    axial_ratio = hfss.post.get_solution_data("Axial Ratio", "Far Fields", context="Infinite Sphere1")
    axial_ratio.plot(plot_name="Axial Ratio", show=False, save_path=os.path.join(results_folder, "AxialRatio.png"))

    # Save project
    hfss.save_project()
    logger.log("Simulation completed successfully")

    # Write completion status
    status_path = os.path.join(os.getcwd(), 'code_base', 'circular_patch_2GHz_FR4', 'status.txt')
    with open(status_path, "w") as f:
        f.write("COMPLETED")

except Exception as e:
    error_msg = f"Simulation failed: {str(e)}"
    try:
        logger.log(error_msg, level='error')
    except:
        # Fallback logging if logger failed
        with open(os.path.join(os.getcwd(), 'code_base', 'circular_patch_2GHz_FR4', 'error.log'), 'w') as f:
            f.write(error_msg)
    status_path = os.path.join(os.getcwd(), 'code_base', 'circular_patch_2GHz_FR4', 'status.txt')
    with open(status_path, "w") as f:
        f.write(f"ERROR: {str(e)}")
    raise
finally:
    try:
        hfss.release_desktop()
    except:
        pass