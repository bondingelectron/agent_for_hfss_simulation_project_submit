
import os
import logging
from typing import Dict, Optional
from ansys.aedt.core import Desktop, Hfss

def read_aedt_file(aedt_path: str) -> Dict:
    """
    Read and extract information from an AEDT file using PyAEDT.

    This function opens an AEDT (Ansys Electronics Desktop) file, connects to its HFSS design,
    and extracts key information about the project, including project name, design name, design type,
    model units, objects, materials, analysis setups, boundary conditions, excitations, and mesh operations.
    The information is returned in a structured dictionary. Logging is configured to output to both
    a file ('read_aedt_info.log') and the console for debugging and tracking.

    Args:
        aedt_path (str): Absolute path to the .aedt file to be read.
        

    Returns:
        Dict: A dictionary containing the extracted information with the following keys:
            - success (bool): True if the file was read successfully, False otherwise.
            - project_name (str or None): Name of the project, if available.
            - design_name (str or None): Name of the HFSS design, if available.
            - design_type (str or None): Type of the design (e.g., "HFSS"), if available.
            - model_units (str or None): Units used in the model (e.g., "mm"), if available.
            - objects (list of str or None): List of object names in the model, if available.
            - materials (list of str or None): List of material names used, if available.
            - setups (list of str or None): List of analysis setup names, if available.
            - boundaries (list of str or None): List of boundary condition names, if available.
            - excitations (list of str or None): List of excitation names, if available.
            - mesh_operations (list of str or None): List of mesh operation names, if available.
            - errors (list of str): List of error messages encountered during processing, if any.

    Raises:
        FileNotFoundError: If the specified .aedt file does not exist.
        RuntimeError: If the AEDT session cannot be initialized or the project/design cannot be accessed.

    Example:
        >>> info = read_aedt_info(
        ...     aedt_path="D:/projects/cylinder_design.aedt",
        ...     aedt_version="2023.1",
        ...     non_graphical=False
        ... )
        >>> if info["success"]:
        ...     print(f"Project: {info['project_name']}, Design: {info['design_name']}")
        ...     print(f"Objects: {info['objects']}")
        ... else:
        ...     print(f"Errors: {info['errors']}")
    """

    aedt_version = "2023.1"
    non_graphical = False

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('read_aedt_info.log'),
            logging.StreamHandler()
        ]
    )
    logger = logging.getLogger(__name__)

    # Initialize result dictionary
    result = {
        "success": False,
        "project_name": None,
        "design_name": None,
        "design_type": None,
        "model_units": None,
        "objects": None,
        "materials": None,
        "setups": None,
        "boundaries": None,
        "excitations": None,
        "mesh_operations": None,
        "errors": []
    }

    # Validate file path
    aedt_path = os.path.expanduser(aedt_path)
    if not os.path.exists(aedt_path):
        error_msg = f"AEDT file not found: {aedt_path}"
        logger.error(error_msg)
        result["errors"].append(error_msg)
        return result

    desktop = None
    try:
        logger.info(f"Opening AEDT file: {aedt_path}")

        # Initialize AEDT Desktop session
        desktop = Desktop(version=aedt_version, non_graphical=non_graphical)
        
        # Load the project
        desktop.load_project(aedt_path, "")
        logger.info("Project opened successfully")

        # Get active project
        project = desktop.active_project
        if not project:
            error_msg = "No active project found"
            logger.warning(error_msg)
            result["errors"].append(error_msg)
        else:
            try:
                result["project_name"] = project.__name__
                logger.info(f"Project name: {project.__name__}")
            except Exception as e:
                error_msg = f"Could not get project name: {str(e)}"
                logger.warning(error_msg)
                result["errors"].append(error_msg)

        # Get design names
        design_names = project.__repr__ if project else []
        if not design_names:
            error_msg = "No designs found in the project"
            logger.warning(error_msg)
            result["errors"].append(error_msg)

        # Connect to the first HFSS design or default
        try:
            hfss = Hfss(design=design_names[0]) if design_names else Hfss()
            result["design_name"] = hfss.design_name
            result["design_type"] = hfss.design_type
            logger.info(f"Connected to design: {hfss.design_name}")
            logger.info(f"Design type: {hfss.design_type}")
        except Exception as e:
            error_msg = f"Error accessing HFSS design: {str(e)}"
            logger.error(error_msg)
            result["errors"].append(error_msg)
            try:
                hfss = Hfss()
                result["design_name"] = hfss.design_name
                result["design_type"] = hfss.design_type
                logger.info(f"Connected to default design: {hfss.design_name}")
            except Exception as e2:
                error_msg = f"Error creating default HFSS object: {str(e2)}"
                logger.error(error_msg)
                result["errors"].append(error_msg)
                return result

        # Extract model units
        try:
            result["model_units"] = hfss.modeler.model_units
            logger.info(f"Model units: {result['model_units']}")
        except Exception as e:
            error_msg = f"Error getting model units: {str(e)}"
            logger.warning(error_msg)
            result["errors"].append(error_msg)

        # Extract object information
        try:
            result["objects"] = hfss.modeler.object_names
            logger.info(f"Objects in model: {result['objects']}")
        except Exception as e:
            error_msg = f"Error getting object names: {str(e)}"
            logger.warning(error_msg)
            result["errors"].append(error_msg)

        # Extract material information
        try:
            result["materials"] = list(hfss.materials.material_keys.keys())
            logger.info(f"Materials used: {result['materials']}")
        except Exception as e:
            error_msg = f"Error getting materials: {str(e)}"
            logger.warning(error_msg)
            result["errors"].append(error_msg)

        # Extract setup information
        try:
            result["setups"] = [setup.name for setup in hfss.setups]
            logger.info(f"Analysis setups: {result['setups']}")
        except Exception as e:
            error_msg = f"Error getting setups: {str(e)}"
            logger.warning(error_msg)
            result["errors"].append(error_msg)

        # Extract boundary conditions
        try:
            result["boundaries"] = [b.name for b in hfss.boundaries]
            logger.info(f"Boundary conditions: {result['boundaries']}")
        except Exception as e:
            error_msg = f"Error getting boundaries: {str(e)}"
            logger.warning(error_msg)
            result["errors"].append(error_msg)

        # Extract excitations
        try:
            result["excitations"] = [e.name for e in hfss.excitations]
            logger.info(f"Excitations: {result['excitations']}")
        except Exception as e:
            error_msg = f"Error getting excitations: {str(e)}"
            logger.warning(error_msg)
            result["errors"].append(error_msg)

        # Extract mesh operations
        try:
            result["mesh_operations"] = [m.name for m in hfss.mesh_operations]
            logger.info(f"Mesh operations: {result['mesh_operations']}")
        except (AttributeError, Exception) as e:
            error_msg = f"Error getting mesh operations: {str(e)}"
            logger.warning(error_msg)
            result["errors"].append(error_msg)

        result["success"] = True
        logger.info("=== End of Project Information ===")

    except Exception as e:
        error_msg = f"Error reading AEDT file: {str(e)}"
        logger.error(error_msg)
        result["errors"].append(error_msg)

    finally:
        # Release AEDT resources
        if desktop:
            try:
                desktop.release_desktop()
                logger.info("AEDT session released")
            except Exception as e:
                error_msg = f"Error releasing AEDT session: {str(e)}"
                logger.error(error_msg)
                result["errors"].append(error_msg)

    return result


#print(read_aedt_file(r"D:\college activities\AI_for_Sci_Beijing\project\rectangular_waveguide_simulation\rectangular_waveguide.aedt"))

def inspect_aedt_file(file_path):
    """
    Read the contents of an .aedt file to retrieve project details.

    Args:
        file_path (str): The absolute path to the .aedt file, e.g., "D:/projects/cylinder_design.aedt"

    Returns:
        str: Detailed information from the AEDT project file
        None: If the file reading fails
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # 定义开始和结束标记
        start_marker = "$begin 'AnsoftProject'"
        end_marker = "$end 'AnsoftProject'"
        
        # 查找开始和结束标记的位置
        start_index = content.find(start_marker)
        end_index = content.find(end_marker)
        
        # 如果找到开始和结束标记，则取出它们之间的内容
        
        content = content[start_index: end_index + len(end_marker)]
        
        return content
    except FileNotFoundError:
        print(f"错误: 文件 {file_path} 未找到")
        return None
    except UnicodeDecodeError:
        print(f"错误: 文件 {file_path} 编码错误，无法以 UTF-8 解码")
        return None
    except Exception as e:
        print(f"错误: 读取文件 {file_path} 时发生未知错误: {str(e)}")
        return None
    

if __name__ == "__main__":
    print(inspect_aedt_file(r"D:\college activities\AI_for_Sci_Beijing\project\code_base\create airbox\cylinder_design.aedt"))






