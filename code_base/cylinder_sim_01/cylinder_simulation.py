import logging
from ansys.aedt.core import Hfss
from ansys.aedt.core.generic.constants import Plane

# Configure logging
logging.basicConfig(
    filename='simulation.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

try:
    # Initialize HFSS session with specified version
    hfss = Hfss(version="2023.1")
    modeler = hfss.modeler
    logging.info("HFSS 2023 R1 session initialized")

    # Create scaled cylinder (100x original size)
    cylinder = modeler.create_cylinder(
        orientation=Plane.XY,
        origin=[0, 0, 0],
        radius=0.2,    # 200mm in meters
        height=0.2,    # 200mm in meters
        name="CopperCylinder",
        material="copper"
    )

    # Create air region bounding box
    # Create air region with automatic boundaries
    air_box = modeler.create_air_region(
        x_pos=0.5, x_neg=0.5,
        y_pos=0.5, y_neg=0.5, 
        z_pos=0.3, z_neg=0.3
    )
    
    if not cylinder:
        raise ValueError("Failed to create cylinder geometry")
        
    logging.info(f"Cylinder created - ID: {cylinder.id}")

    # Save and release resources
    import os
    project_dir = os.path.abspath("cylinder_sim_01")
    os.makedirs(project_dir, exist_ok=True)
    project_path = os.path.join(project_dir, "cylinder_design.aedt")
    hfss.save_project(project_path)
    logging.info(f"Project saved to {project_path}")

except Exception as e:
    logging.error(f"Simulation failed: {str(e)}")
    raise

finally:
    if 'hfss' in locals():
        hfss.release_desktop()
        logging.info("HFSS session closed")
