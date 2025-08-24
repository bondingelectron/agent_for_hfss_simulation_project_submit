import logging
import os
from ansys.aedt.core import Hfss
from ansys.aedt.core.generic.constants import Plane

# Configure logging
logging.basicConfig(
    filename='cylinder_creation.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def create_copper_cylinder():
    """Create a copper cylinder with specified dimensions and save the project."""
    hfss = None
    try:
        # Initialize HFSS session with specified version
        hfss = Hfss(version="2023.1")
        modeler = hfss.modeler
        logging.info("HFSS 2023 R1 session initialized successfully")
        
        # Create copper cylinder with specified dimensions
        # Note: PyAEDT uses meters as the unit, so we convert mm to meters
        cylinder = modeler.create_cylinder(
            orientation=Plane.XY,  # Cylinder axis along Z direction
            origin=[0, 0, 0],      # Center at origin
            radius=10,          # 10mm radius
            height=2,           # 2mm height
            name="CopperCylinder_2mm_10mm",
            material="copper"
        )
        
        if not cylinder:
            raise ValueError("Failed to create cylinder geometry")
            
        logging.info(f"Cylinder created successfully - ID: {cylinder.id}, Name: {cylinder.name}")
        logging.info(f"Cylinder dimensions: Radius=10mm, Height=2mm, Material=copper")
        
        # Create air region for simulation context
        air_box = modeler.create_air_region(
            x_pos=20e-3, x_neg=20e-3,  # 20mm padding in X direction
            y_pos=20e-3, y_neg=20e-3,  # 20mm padding in Y direction
            z_pos=10e-3, z_neg=10e-3   # 10mm padding in Z direction
        )
        
        if air_box:
            logging.info(f"Air region created successfully - ID: {air_box.id}")
        
        # Save project to current directory
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_path = os.path.join(current_dir, "copper_cylinder_2mm_10mm.aedt")
        hfss.save_project(project_path)
        
        logging.info(f"Project saved successfully to: {project_path}")
        print(f"✓ Cylinder created and project saved to: {project_path}")
        print(f"✓ Cylinder dimensions: Radius=10mm, Height=2mm, Material=copper")
        
        return cylinder, project_path
        
    except Exception as e:
        logging.error(f"Cylinder creation failed: {str(e)}")
        print(f"✗ Error: {str(e)}")
        raise
        
    finally:
        # Clean up resources
        if hfss:
            hfss.release_desktop()
            logging.info("HFSS session closed")

if __name__ == "__main__":
    print("Starting copper cylinder creation...")
    print("Dimensions: Height=2mm, Radius=10mm, Material=copper")
    create_copper_cylinder()
    print("Cylinder creation process completed.")
