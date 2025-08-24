# Universal PyAEDT Simulation Template for HFSS

-   This document provides a general-purpose template for automating simulations in Ansys HFSS using PyAEDT (version 0.18.0) with AEDT 2023.1. The template is designed to be modular, flexible, and reusable, supporting a wide range of workflows including session initialization, model creation, boundary and excitation setup, analysis configuration, design validation, simulation execution, result extraction, and visualization. It is intended to enable an AI to map natural language simulation requirements to accurate Python scripts by referencing the structured configuration and detailed explanations below. The template aligns with the PyAEDT API documentation at https://aedt.docs.pyansys.com/version/stable/API/index.html.
-   The template uses a centralized SIMULATION_CONFIG dictionary to define parameters, allowing easy customization for different scenarios. Each function is self-contained and handles errors robustly to address common issues like project lock conflicts or validation failures. Use the sections below to adapt the template for specific tasks such as modeling, analysis setup, or result extraction.

## Structure

    import os
    from ansys.aedt.core import Hfss, Desktop
    #import numpy as np
    import shutil
    import csv

    aedt_version = "2023.1"  # AEDT 版本
    project_path = r"" or create a new project
    desktop = Desktop(version=aedt_version, non_graphical=False)


    try:
        # 强制关闭现有 Desktop 会话（避免 PID 冲突）
        #desktop.close_desktop()

    # 打开现有项目或者创建新项目
        desktop.load_project(project_path, "")  #若是创建新项目，则把新设计名设置为系统默认，若是加载已有项目，则把设计连接到项目的已有设计中的第一个设计，注意：除非用户主动说明，否则不要自行在已有项目中创建新设计，而是要在已有设计中进行操作。

    # 初始化 HFSS，连接到项目中的现有设计（假设为 HFSSDesign1）
        hfss = Hfss()


        #你应该在这里实现所有的仿真功能


    
    finally:
    # 释放 AEDT 资源（简化调用）
        desktop.release_desktop()
        print("done")





## Imports and Dependencies
-   The imports section includes essential Python libraries and PyAEDT modules required for HFSS simulations. The ansys.aedt.core module provides access to the Desktop and Hfss classes for session management and simulation tasks. The os, shutil, and csv modules handle file operations and data processing, while numpy supports numerical computations. These imports ensure the script can initialize AEDT, manage projects, create models, run simulations, and process results.

import os
import shutil
import csv
from ansys.aedt.core import Desktop, Hfss
import numpy as np

## Simulation Configuration
-   The SIMULATION_CONFIG dictionary centralizes all simulation parameters, making the template adaptable to various scenarios. It includes:

aedt_version: AEDT version (e.g., "2023.1").
project_path: Path to the AEDT project file.
design_name: Name of the HFSS design (e.g., "HFSSDesign1").
output_dir: Directory for saving results (e.g., CSV files, images).
objects: List of dictionaries defining objects to create (e.g., cylinders, boxes) with properties like position, size, and material.
boolean_operations: List of dictionaries specifying boolean operations (e.g., subtract, unite).
boundaries: List of boundary conditions (e.g., Perfect E, Radiation).
excitations: List of excitations (e.g., wave ports, lumped ports).
setups: List of analysis setups (e.g., frequency sweeps).
variations: Dictionary of sweep variables (e.g., Freq, custom variables).
parameters: Dictionary of batch simulation parameters (e.g., variable ranges).

The AI can modify this dictionary based on natural language input, such as changing object types or adding new boundaries.
SIMULATION_CONFIG = {
    "aedt_version": "2023.1",
    "project_path": r"path/to/your/project.aedt",
    "design_name": "YourDesignName",
    "output_dir": r"path/to/output/directory",
    "objects": [],  # Example: [{"name": "box1", "type": "box", "position": [0, 0, 0], "dimensions": [10, 10, 10], "material": "copper"}]
    "boolean_operations": [],  # Example: [{"type": "subtract", "blank": ["box1"], "tool": ["box2"], "keep_originals": True}]
    "boundaries": [],  # Example: [{"type": "perfect_e", "faces": ["face_id"], "name": "PEC1"}]
    "excitations": [],  # Example: [{"type": "wave_port", "face_id": "face_id", "name": "Port1"}]
    "setups": [],  # Example: [{"name": "Setup1", "solution_frequency": "1GHz", "sweep_name": "Sweep1", "start_freq": "0.5GHz", "stop_freq": "2GHz", "step_freq": "0.1GHz"}]
    "variations": {"Freq": ["All"]},  # Example: {"Freq": ["All"], "$var1": ["All"]}
    "parameters": {}  # Example: {"param1": [1, 2, 3], "param2": [4, 5, 6]}
}

## Initialize AEDT Session
-   This function initializes the AEDT Desktop session, removes any project lock files to prevent conflicts (e.g., "Project is locked" errors), and loads the specified project and HFSS design. It returns the Desktop and Hfss objects for subsequent operations. The function uses non_graphical=False for interactive debugging, as recommended in the PyAEDT documentation. It ensures robust session management by closing existing sessions and handling errors gracefully.
def initialize_aedt(config):
    lock_file = config["project_path"] + ".lock"
    if os.path.exists(lock_file):
        try:
            os.remove(lock_file)
            print(f"Lock file {lock_file} removed.")
        except Exception as e:
            print(f"Error removing lock file: {e}")
            raise
    desktop = Desktop(version=config["aedt_version"], non_graphical=config.get("non_graphical", False))
    try:
        desktop.force_close_desktop()
        desktop.open_project(config["project_path"])
        hfss = Hfss(design=config["design_name"])
        return desktop, hfss
    except Exception as e:
        desktop.release_desktop()
        print(f"Error initializing AEDT: {e}")
        raise

## Model Creation
-   The create_or_update_objects function creates or updates 3D objects in the HFSS model based on the objects list in the configuration. It supports common object types like cylinders, boxes, and spheres, with properties such as position, size, and material. If an object exists, it checks for parameter mismatches and recreates it if necessary. This function is ideal for modeling tasks like creating antennas, waveguides, or dielectric structures.
def create_or_update_objects(hfss, config, params=None):
    current_objects = hfss.modeler.object_names
    for obj in config["objects"]:
        obj_name = obj["name"]
        obj_type = obj["type"]
        obj_params = obj.copy()
        
        # Apply dynamic parameters if provided
        if params:
            for key, value in params.items():
                if key in obj_params:
                    obj_params[key] = value
        
        # Check if object exists and matches parameters
        if obj_name in current_objects:
            try:
                existing_obj = hfss.modeler.get_object_by_name(obj_name)
                matches = True
                if obj_type == "cylinder":
                    matches = (abs(existing_obj.origin[2] - obj_params["origin"][2]) < 1e-6 and
                               abs(existing_obj.height - obj_params["height"]) < 1e-6)
                elif obj_type == "box":
                    matches = (existing_obj.position == obj_params["position"] and
                               existing_obj.dimensions == obj_params["dimensions"])
                if matches:
                    print(f"Object '{obj_name}' matches parameters. Skipping creation.")
                    continue
                else:
                    print(f"Object '{obj_name}' parameters mismatch. Deleting and recreating.")
                    hfss.modeler.delete(obj_name)
            except Exception as e:
                print(f"Error checking object '{obj_name}': {e}")
                hfss.modeler.delete(obj_name)
        
        # Create new object
        try:
            if obj_type == "cylinder":
                hfss.modeler.create_cylinder(
                    orientation=obj_params["orientation"],
                    origin=obj_params["origin"],
                    radius=obj_params["radius"],
                    height=obj_params["height"],
                    num_sides=obj_params.get("num_sides", 0),
                    name=obj_name,
                    material=obj_params["material"]
                )
            elif obj_type == "box":
                hfss.modeler.create_box(
                    position=obj_params["position"],
                    dimensions=obj_params["dimensions"],
                    name=obj_name,
                    material=obj_params["material"]
                )
            elif obj_type == "sphere":
                hfss.modeler.create_sphere(
                    center=obj_params["center"],
                    radius=obj_params["radius"],
                    name=obj_name,
                    material=obj_params["material"]
                )
            else:
                raise ValueError(f"Unsupported object type: {obj_type}")
            print(f"Object '{obj_name}' created.")
        except Exception as e:
            print(f"Error creating object '{obj_name}': {e}")
            raise

## Boolean Operations
-   This function performs boolean operations like subtract, unite, or intersect using the HFSS Modeler class. Operations are defined in config["boolean_operations"] with blank and tool lists, supporting options like keeping original objects. This is useful for creating complex geometries, such as cutting holes or combining parts, and helps prevent validation errors like object intersections.
def perform_boolean_operations(hfss, config):
    current_objects = hfss.modeler.object_names
    for op in config.get("boolean_operations", []):
        blank_list = op["blank"]
        tool_list = op["tool"]
        keep_originals = op.get("keep_originals", True)
        
        # Verify objects exist
        missing = [obj for obj in blank_list + tool_list if obj not in current_objects]
        if missing:
            raise Exception(f"Missing objects for boolean operation: {missing}")
        
        try:
            if op["type"] == "subtract":
                hfss.modeler.subtract(
                    blank_list=blank_list,
                    tool_list=tool_list,
                    keep_originals=keep_originals
                )
            elif op["type"] == "unite":
                hfss.modeler.unite(
                    object_list=blank_list + tool_list,
                    keep_originals=keep_originals
                )
            elif op["type"] == "intersect":
                hfss.modeler.intersect(
                    object_list=blank_list + tool_list,
                    keep_originals=keep_originals
                )
            else:
                raise ValueError(f"Unsupported boolean operation: {op['type']}")
            print(f"Boolean operation '{op['type']}' completed: {tool_list} on {blank_list}")
        except Exception as e:
            print(f"Error during boolean operation ({op['type']}): {e}")
            raise

## Boundary Conditions Setup
-   This function assigns boundary conditions in HFSS using the Boundaries class, such as Perfect E, Radiation, or Perfectly Matched Layers (PML). Boundaries are specified in config["boundaries"] with details like face IDs or object names. This is critical for defining electromagnetic environments, such as conductive surfaces or open boundaries.
def apply_boundaries(hfss, config):
    for boundary in config.get("boundaries", []):
        try:
            if boundary["type"] == "perfect_e":
                hfss.assign_perfect_e(
                    faces=boundary["faces"],
                    name=boundary["name"]
                )
            elif boundary["type"] == "radiation":
                hfss.assign_radiation(
                    faces=boundary["faces"],
                    name=boundary["name"]
                )
            elif boundary["type"] == "pml":
                hfss.create_pml(
                    faces=boundary["faces"],
                    name=boundary["name"],
                    properties=boundary.get("properties", {})
                )
            else:
                raise ValueError(f"Unsupported boundary type: {boundary['type']}")
            print(f"Boundary '{boundary['name']}' applied.")
        except Exception as e:
            print(f"Error applying boundary '{boundary['name']}': {e}")
            raise

## Excitation Setup
-   This function sets up excitations like wave ports or lumped ports using the Excitations class in HFSS. Excitations are defined in config["excitations"] with parameters like face IDs and port names. This supports driven modal or terminal solutions, essential for RF and microwave simulations.
def apply_excitations(hfss, config):
    for exc in config.get("excitations", []):
        try:
            if exc["type"] == "wave_port":
                hfss.create_wave_port(
                    face_id=exc["face_id"],
                    port_name=exc["name"],
                    modes=exc.get("modes", 1)
                )
            elif exc["type"] == "lumped_port":
                hfss.create_lumped_port(
                    start_point=exc["start_point"],
                    end_point=exc["end_point"],
                    name=exc["name"],
                    impedance=exc.get("impedance", "50ohm")
                )
            else:
                raise ValueError(f"Unsupported excitation type: {exc['type']}")
            print(f"Excitation '{exc['name']}' applied.")
        except Exception as e:
            print(f"Error applying excitation '{exc['name']}': {e}")
            raise

## Analysis Setup
-   This function configures analysis setups in HFSS, such as frequency sweeps or adaptive passes, using the Setups class. Setups are defined in config["setups"] with parameters like solution frequency and sweep ranges. This supports driven modal, eigenmode, or transient solutions, enabling parametric sweeps for frequency or variable studies.
def setup_analysis(hfss, config):
    for setup in config.get("setups", []):
        try:
            new_setup = hfss.create_setup(name=setup["name"])
            new_setup.solution_frequency = setup["solution_frequency"]
            if "sweep_name" in setup:
                new_setup.add_frequency_sweep(
                    sweep_name=setup["sweep_name"],
                    sweep_frequency_start=setup["start_freq"],
                    sweep_frequency_stop=setup["stop_freq"],
                    sweep_frequency_step=setup["step_freq"],
                    sweep_type=setup.get("sweep_type", "Discrete")
                )
            print(f"Analysis setup '{setup['name']}' created.")
        except Exception as e:
            print(f"Error creating setup '{setup['name']}': {e}")
            raise

## Design Validation
-   This function validates the HFSS design using validate_full_design to check for geometric, material, or setup errors (e.g., object intersections). It handles both boolean and tuple return types, logging detailed errors to diagnose issues like those seen in previous logs ("Parts intersect"). Validation ensures the simulation is physically valid before execution.
def validate_design(hfss):
    try:
        validation_result = hfss.validate_full_design()
        if isinstance(validation_result, bool):
            if validation_result:
                print("Validation Check passed.")
                return True
            else:
                print("Validation Check failed.")
                return False
        elif isinstance(validation_result, (tuple, list)) and len(validation_result) == 2:
            errors, passed = validation_result
            if passed:
                print("Validation Check passed.")
                return True
            else:
                print("Validation Check failed. Errors found:")
                for error in errors:
                    print(f" - {error}")
                return False
        else:
            print(f"Unexpected validation result: {validation_result}")
            return False
    except Exception as e:
        print(f"Error during validation: {e}")
        return False

## Simulation Execution
-   This function executes the HFSS simulation using analyze_all, which runs all configured setups. It optionally validates the design first and supports parallel processing or cluster submission if specified in the configuration. The function ensures robust execution with error handling for simulation failures.
def run_simulation(hfss, config, validate=True):
    if validate and not validate_design(hfss):
        print("Validation failed, but continuing...")
    try:
        hfss.analyze_all()
        print("Simulation completed.")
        return True
    except Exception as e:
        print(f"Error during simulation: {e}")
        return False

## Result Extraction
-   This function extracts simulation results, such as S-parameters, using the Post class. It creates a Modal Solution Data report with expressions (e.g., dB(S(port1,port2))) and exports to CSV. The function supports custom processing (e.g., filtering rows) and dynamic report naming based on parameters. This is useful for extracting S-parameters, VSWR, or field data.
def extract_results(hfss, config, params=None):
    try:
        ports = config.get("ports", [])
        if not ports:
            raise Exception("No ports specified in configuration.")
        
        # Construct expressions (e.g., S-parameters)
        expressions = [f"dB(S({p2},{p1}))" for p1 in ports for p2 in ports]
        
        # Generate report name
        report_name = "Results_Report"
        if params:
            report_name += f"_param{params.get('key', '')}"
        
        # Get setup name
        setup_name = hfss.setups[0].name
        print(f"Using setup: {setup_name}")
        
        # Create Modal Solution Data Report
        report = hfss.post.reports_by_category.modal_solution(
            setup=setup_name,
            plot_name=report_name
        )
        report.expressions = expressions
        report.primary_sweep = "Freq"
        report.variations = config.get("variations", {})
        report.create()
        
        # Verify report creation
        if report_name not in hfss.post.all_report_names:
            print(f"Error: Report '{report_name}' was not created.")
            return False
        
        # Export to CSV
        default_csv_path = os.path.join(hfss.working_directory, f"{report_name}.csv")
        output_file = os.path.join(config["output_dir"], f"{report_name}.csv")
        os.makedirs(config["output_dir"], exist_ok=True)
        report.export_to_csv(default_csv_path)
        shutil.move(default_csv_path, output_file)
        
        # Optional: Process CSV (e.g., filter rows)
        rows_to_keep = []
        with open(output_file, 'r', newline='', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile)
            header = next(reader)
            rows_to_keep.append(header)
            for row in reader:
                if row and str(row[0]).strip() != "0.5":  # Example filter
                    rows_to_keep.append(row)
        
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerows(rows_to_keep)
        
        print(f"Results saved to {output_file}")
        return True
    except Exception as e:
        print(f"Error extracting results: {e}")
        return False

## Batch Simulation
-   This function runs batch simulations by iterating over parameter combinations defined in config["parameters"]. It calls run_single_simulation for each parameter set, logging success or failure. This supports parametric studies, such as varying geometric dimensions or material properties, and is ideal for large-scale simulations.
def run_batch_simulations(config):
    param_sets = config.get("parameters", {})
    if not param_sets:
        print("No parameters defined for batch simulation.")
        return
    
    # Generate all combinations (example assumes two parameters)
    param_keys = list(param_sets.keys())
    if len(param_keys) >= 2:
        param1_values = param_sets[param_keys[0]]
        param2_values = param_sets[param_keys[1]]
        for p1 in param1_values:
            for p2 in param2_values:
                params = {param_keys[0]: p1, param_keys[1]: p2}
                print(f"Running simulation with params: {params}")
                success = run_single_simulation(config, params)
                print(f"Simulation with params {params} {'succeeded' if success else 'failed'}")
    else:
        for p in param_sets.get(param_keys[0], []):
            params = {param_keys[0]: p}
            print(f"Running simulation with params: {params}")
            success = run_single_simulation(config, params)
            print(f"Simulation with params {params} {'succeeded' if success else 'failed'}")

## Project Management
-   This function handles project management tasks, such as saving the project or exporting models/results, using the Desktop and Hfss classes. It ensures the project is preserved and can export to formats like .aedt or .def for further analysis.
def manage_project(hfss, config):
    try:
        hfss.save_project()
        print("Project saved.")
        # Optional: Export model or results
        if "export_model" in config:
            hfss.export_model(file_path=os.path.join(config["output_dir"], config["export_model"]))
        return True
    except Exception as e:
        print(f"Error managing project: {e}")
        return False

## Result Visualization
-   This function creates visualizations, such as S-parameter plots or field distributions, using the Post class. It generates rectangular plots or 3D field plots and exports them as images. This is useful for analyzing simulation results visually, supporting formats like PNG or JPEG.
def visualize_results(hfss, config):
    try:
        ports = config.get("ports", [])
        if not ports:
            raise Exception("No ports specified for visualization.")
        
        expressions = [f"S({p1},{p2})" for p1 in ports for p2 in ports]
        plot_name = "Visualization_Plot"
        report = hfss.post.reports_by_category.modal_solution(
            setup=hfss.setups[0].name,
            plot_name=plot_name
        )
        report.expressions = expressions
        report.primary_sweep = "Freq"
        report.variations = config.get("variations", {})
        report.create()
        report.export_image(os.path.join(config["output_dir"], f"{plot_name}.png"))
        print("Visualization exported.")
        return True
    except Exception as e:
        print(f"Error visualizing results: {e}")
        return False

## Resource Release
-   This function releases AEDT resources using the Desktop class, closing the session to prevent memory leaks or process conflicts (e.g., lingering PIDs). It is typically called in a finally block to ensure cleanup, even if errors occur.
def release_resources(desktop):
    try:
        desktop.release_desktop()
        print("AEDT resources released.")
    except Exception as e:
        print(f"Error releasing resources: {e}")

Complete Simulation Workflow
This function orchestrates a single simulation, combining initialization, modeling, operations, setup, validation, execution, result extraction, visualization, and project management. It accepts dynamic parameters for flexibility and returns True on success or False on failure. The AI can call this function for single runs or integrate it into batch processing.
def run_single_simulation(config, params=None):
    desktop, hfss = initialize_aedt(config)
    try:
        create_or_update_objects(hfss, config, params)
        perform_boolean_operations(hfss, config)
        apply_boundaries(hfss, config)
        apply_excitations(hfss, config)
        setup_analysis(hfss, config)
        if validate_design(hfss):
            run_simulation(hfss, config, validate=True)
        extract_results(hfss, config, params)
        visualize_results(hfss, config)
        manage_project(hfss, config)
        return True
    except Exception as e:
        print(f"Error in workflow: {e}")
        return False
    finally:
        release_resources(desktop)

## Entry Point
-   The main entry point runs the batch simulation workflow by default, using the SIMULATION_CONFIG. The AI can modify this section to run a single simulation with specific parameters or add custom workflows (e.g., plotting results with Matplotlib).
if __name__ == "__main__":
    run_batch_simulations(SIMULATION_CONFIG)

## Example Usage
-   To use this template, configure SIMULATION_CONFIG with your project details and simulation parameters. For example, to simulate a waveguide with a port and extract S-parameters:

Update SIMULATION_CONFIG:SIMULATION_CONFIG = {
    "aedt_version": "2023.1",
    "project_path": r"path/to/waveguide.aedt",
    "design_name": "WaveguideDesign",
    "output_dir": r"path/to/output",
    "objects": [
        {"name": "waveguide", "type": "box", "position": [0, 0, 0], "dimensions": [100, 50, 20], "material": "copper"}
    ],
    "excitations": [
        {"type": "wave_port", "face_id": "face1", "name": "Port1"}
    ],
    "setups": [
        {"name": "Setup1", "solution_frequency": "10GHz", "sweep_name": "Sweep1", "start_freq": "8GHz", "stop_freq": "12GHz", "step_freq": "0.1GHz"}
    ],
    "ports": ["Port1"],
    "variations": {"Freq": ["All"]}
}





## Debugging Tips

Validation Failures: Use hfss.modeler.get_object_bounding_box(obj_name) to check object positions and avoid intersections.
Setup Issues: Verify setup names with print([setup.name for setup in hfss.setups]).
Result Extraction: Check available ports with print(hfss.excitations) and sweep variables with print(hfss.available_variations).
Logs: Enable debug logging with from ansys.aedt.core import set_log_level; set_log_level("DEBUG").

This template covers most PyAEDT Desktop and Hfss functionalities, enabling the AI to generate scripts for diverse tasks like antenna design, filter simulation, or parametric studies.