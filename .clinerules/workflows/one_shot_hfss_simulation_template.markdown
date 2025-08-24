# One-Shot Ansys HFSS Simulation Template Using PyAEDT

This template provides a structured process for performing one-shot Ansys HFSS simulations using PyAEDT (version 0.18.0) with AEDT 2023 R1. It is designed to convert user simulation requirements (e.g., creating objects, setting up boundaries, running simulations, and extracting results) into precise Python scripts, execute them, analyze the results, and report findings to the user. The template assumes access to AEDT 2023 R1 and `mcp` tools for PyAEDT function lookup, as documented at https://aedt.docs.pyansys.com/version/stable/API/index.html. It is intended to assist an AI or user in generating accurate simulation scripts from natural language inputs, ensuring robust error handling and clear reporting.

The process follows a sequence of steps: gathering user requirements, writing and running a PyAEDT script, analyzing results, reporting to the user, and confirming whether to iterate. The template is modular, with each step encapsulated in a function, and uses a configuration-driven approach for flexibility. The tone is professional yet approachable, thanking the user for their request and providing humble, concise explanations, similar to the PR review guidelines.

## Prerequisites

- **AEDT 2023 R1**: Installed and authenticated on the system (e.g., at `D:\2023ansys hfss\v231\Win64`).
- **PyAEDT**: Version 0.18.0 installed (`pip install pyaedt`).
- **Python**: Version 3.11.13 (conda-forge recommended).
- **MCP Tools**: Access to `mcp` servers for PyAEDT function lookup.
- **Working Directory**: A directory with write permissions for saving scripts and results.
- **User Request**: A clear simulation requirement (e.g., "Create a cylinder with radius 10 mm, height 20 mm, material copper, and run a frequency sweep from 1 to 10 GHz").

## Simulation Process

### 1. Gather Information

This step collects and clarifies the user’s simulation requirements, identifies necessary PyAEDT functions, and prepares the configuration. It ensures the script addresses the user’s needs accurately.

1. **Understand the Simulation Request**:
   - Break down the user’s request into components: objects (e.g., cylinder, box), boundaries, excitations, analysis setups, and desired outputs (e.g., S-parameters, field plots).
   - Example: For "Create a cylinder with radius 10 mm, height 20 mm, material copper, and run a frequency sweep from 1 to 10 GHz," identify:
     - Object: Cylinder (radius=10 mm, height=20 mm, material=copper).
     - Setup: Frequency sweep (1–10 GHz).
     - Output: S-parameters.

2. **Search MCP Tools for PyAEDT Functions**:
   - Use `mcp` servers to find relevant PyAEDT functions (e.g., `hfss.modeler.create_cylinder`, `hfss.create_setup`, `hfss.post.reports_by_category.modal_solution`).
   - Example: For creating a cylinder, locate `create_cylinder` in the Modeler class.

3. **Reference Script Template**:
   - Consult a reference script template (e.g., `script_template.md`) for structure and best practices.
   - Example: Use a configuration dictionary like `SIMULATION_CONFIG` to centralize parameters.

4. **Ask for Clarification if Needed**:
   ```xml
   <ask_followup_question>
   <question>Your request is to [summarize user request]. I need clarification on the following:

   [List specific details needed, e.g., "What is the center position of the cylinder?", "Which ports should be defined for S-parameter extraction?"]

   Please provide these details to proceed with the simulation.</question>
   <options>["Provide details", "Proceed with defaults"]</options>
   </ask_followup_question>
   ```

### 2. Write the PyAEDT Script

This step creates a PyAEDT script based on the gathered information, saves it in a new folder, and prepares it for execution. The script is configuration-driven for flexibility.

1. **Write the Script**:
   - Use the `SIMULATION_CONFIG` dictionary to define parameters.
   - Include functions for initialization, modeling, setup, simulation, and result extraction.
   - Example: For the cylinder request, create a script with `create_cylinder`, `create_setup`, and `export_to_csv`.

2. **Save and Run the Script**:
   - Create a folder under the current working directory (e.g., `simulation_<timestamp>`).
   - Save the script as `simulation.py` and execute it using AEDT 2023 R1.

```python
import os
import shutil
import csv
from datetime import datetime
from ansys.aedt.core import Desktop, Hfss
import numpy as np

# Simulation Configuration
SIMULATION_CONFIG = {
    "aedt_version": "2023.1",
    "project_path": null,  # null for new project
    "design_name": "SimulationDesign",
    "output_dir": os.path.join(os.getcwd(), f"simulation_{datetime.now().strftime('%Y%m%d_%H%M%S')}"),
    "objects": [],  # Populated based on user request
    "boundaries": [],
    "excitations": [],
    "setups": [],
    "ports": [],
    "variations": {"Freq": ["All"]},
    "parameters": {}
}

def initialize_aedt(config):
    if config["project_path"]:
        lock_file = config["project_path"] + ".lock"
        if os.path.exists(lock_file):
            try:
                os.remove(lock_file)
                print(f"Lock file {lock_file} removed.")
            except Exception as e:
                print(f"Error removing lock file: {e}")
                raise
    desktop = Desktop(version=config["aedt_version"], non_graphical=False)
    try:
        desktop.force_close_desktop()
        if config["project_path"]:
            desktop.open_project(config["project_path"])
        else:
            desktop.create_project(project_name="SimulationProject")
        hfss = Hfss(design=config["design_name"])
        return desktop, hfss
    except Exception as e:
        desktop.release_desktop()
        print(f"Error initializing AEDT: {e}")
        raise

def create_or_update_objects(hfss, config, params=None):
    current_objects = hfss.modeler.object_names
    for obj in config["objects"]:
        obj_name = obj["name"]
        obj_type = obj["type"]
        obj_params = obj.copy()
        if params:
            for key, value in params.items():
                if key in obj_params:
                    obj_params[key] = value
        if obj_name in current_objects:
            try:
                existing_obj = hfss.modeler.get_object_by_name(obj_name)
                matches = True
                if obj_type == "cylinder":
                    matches = (abs(existing_obj.origin[2] - obj_params["origin"][2]) < 1e-6 and
                               abs(existing_obj.height - obj_params["height"]) < 1e-6)
                if matches:
                    print(f"Object '{obj_name}' matches parameters. Skipping creation.")
                    continue
                else:
                    print(f"Object '{obj_name}' parameters mismatch. Deleting and recreating.")
                    hfss.modeler.delete(obj_name)
            except Exception as e:
                print(f"Error checking object '{obj_name}': {e}")
                hfss.modeler.delete(obj_name)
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
            print(f"Object '{obj_name}' created.")
        except Exception as e:
            print(f"Error creating object '{obj_name}': {e}")
            raise

def apply_excitations(hfss, config):
    for exc in config.get("excitations", []):
        try:
            if exc["type"] == "wave_port":
                hfss.create_wave_port(
                    face_id=exc["face_id"],
                    port_name=exc["name"],
                    modes=exc.get("modes", 1)
                )
            print(f"Excitation '{exc['name']}' applied.")
        except Exception as e:
            print(f"Error applying excitation '{exc['name']}': {e}")
            raise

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

def extract_results(hfss, config, params=None):
    try:
        ports = config.get("ports", [])
        if not ports:
            raise Exception("No ports specified in configuration.")
        expressions = [f"dB(S({p2},{p1}))" for p1 in ports for p2 in ports]
        report_name = "Results_Report"
        if params:
            report_name += f"_param{params.get('key', '')}"
        setup_name = hfss.setups[0].name
        print(f"Using setup: {setup_name}")
        report = hfss.post.reports_by_category.modal_solution(
            setup=setup_name,
            plot_name=report_name
        )
        report.expressions = expressions
        report.primary_sweep = "Freq"
        report.variations = config.get("variations", {})
        report.create()
        if report_name not in hfss.post.all_report_names:
            print(f"Error: Report '{report_name}' was not created.")
            return False
        default_csv_path = os.path.join(hfss.working_directory, f"{report_name}.csv")
        output_file = os.path.join(config["output_dir"], f"{report_name}.csv")
        os.makedirs(config["output_dir"], exist_ok=True)
        report.export_to_csv(default_csv_path)
        shutil.move(default_csv_path, output_file)
        print(f"Results saved to {output_file}")
        return True, output_file
    except Exception as e:
        print(f"Error extracting results: {e}")
        return False, None

def run_simulation_workflow(config, params=None):
    desktop, hfss = initialize_aedt(config)
    try:
        create_or_update_objects(hfss, config, params)
        apply_excitations(hfss, config)
        setup_analysis(hfss, config)
        success = run_simulation(hfss, config, validate=True)
        results_success, output_file = extract_results(hfss, config, params)
        hfss.save_project()
        print("Project saved.")
        return success and results_success, output_file
    except Exception as e:
        print(f"Error in workflow: {e}")
        return False, None
    finally:
        desktop.release_desktop()
        print("AEDT resources released.")

if __name__ == "__main__":
    os.makedirs(SIMULATION_CONFIG["output_dir"], exist_ok=True)
    with open(os.path.join(SIMULATION_CONFIG["output_dir"], "simulation.py"), "w") as f:
        f.write(__file__.read())
    success, output_file = run_simulation_workflow(SIMULATION_CONFIG)
```

### 3. Analyze the Result

This step evaluates the simulation outcome, identifies success or failure, and analyzes the generated data using `mcp` tools.

1. **Determine Success or Failure**:
   - Check the return value of `run_simulation_workflow`.
   - If failed, review logs (e.g., `C:\Users\Administrator\AppData\Local\Temp\pyaedt_*.log`) for errors like "Parts intersect" or "Invalid setup."

2. **Analyze Data Using MCP Tools**:
   - **What it is**: Read the output file (e.g., CSV with S-parameters) to understand the data structure.
   - **Why it turned out this way**: Correlate results with simulation setup (e.g., frequency range, object properties).
   - **Association with setup**: Analyze how parameters (e.g., cylinder radius) affect results (e.g., S11 magnitude).
   - **Optimization ideas**: Suggest changes (e.g., adjust mesh settings, refine frequency step).

```python
def analyze_results(success, output_file):
    analysis = {"success": success, "output_file": output_file, "issues": [], "optimization": []}
    if not success:
        analysis["issues"].append("Simulation failed. Check logs at C:\\Users\\Administrator\\AppData\\Local\\Temp\\pyaedt_*.log")
        return analysis
    if output_file and os.path.exists(output_file):
        try:
            import pandas as pd
            df = pd.read_csv(output_file)
            analysis["data_summary"] = f"Output file {output_file} contains {len(df)} rows with columns: {df.columns.tolist()}"
            # Example analysis: Check S11 magnitude
            if "dB(S(Port1,Port1))" in df.columns:
                max_s11 = df["dB(S(Port1,Port1))"].max()
                analysis["data_insights"] = f"Maximum S11: {max_s11:.2f} dB"
                if max_s11 > -10:
                    analysis["optimization"].append("Consider adjusting object dimensions or material to reduce S11.")
        except Exception as e:
            analysis["issues"].append(f"Error reading output file: {e}")
    else:
        analysis["issues"].append("No output file generated.")
    return analysis
```

### 4. Report the Result to the User

This step communicates the simulation outcome and analysis to the user in a clear, friendly manner, including text summaries and data file details.

1. **Report in Text**:
   - Summarize success/failure, key results, and analysis insights.
   - Example: "Thank you for your simulation request! The simulation completed successfully, and S-parameters are saved to `results.csv`. The maximum S11 is -15 dB, indicating good matching."

2. **Open Data Files**:
   - Provide paths to output files (e.g., `.csv`, `.png`).
   - Example: "Results are saved at `path/to/simulation_20250813_1728/Results_Report.csv`."

```xml
<report_results>
<message>Thank you for your simulation request! Here's my assessment:

- **Status**: [Success/Failed]
- **Output**: [Describe output, e.g., "S-parameters saved to {output_file}"]
- **Analysis**: [Summarize key findings, e.g., "Maximum S11 is {max_s11} dB"]
- **Issues**: [List issues if any, e.g., "Validation failed due to object intersection"]
- **Optimization**: [Suggest improvements, e.g., "Try adjusting cylinder radius"]

Please review the results at {output_file}.</message>
</report_results>
```

### 5. Ask if User Wants to Run Simulation Again

This step confirms whether the user wants to repeat the simulation with modified parameters or settings, especially if errors occurred.

```xml
<ask_followup_question>
<question>Based on the simulation results:

- **Status**: [Success/Failed]
- **Issues**: [List issues if any]
- **Output**: [Path to output file]

Would you like me to run the simulation again with modified parameters?</question>
<options>["Yes, modify and rerun", "No, end the task"]</options>
</ask_followup_question>
```

## Example Simulation Process

Let’s walk through an example of simulating a cylinder with radius 10 mm, height 20 mm, material copper, and a frequency sweep from 1 to 10 GHz, extracting S-parameters.

### Step 1: Gather Information

1. **User Request**: "Create a cylinder with radius 10 mm, height 20 mm, material copper, add a wave port, and run a frequency sweep from 1 to 10 GHz."
2. **Breakdown**:
   - Object: Cylinder (radius=10 mm, height=20 mm, material=copper, origin=[0,0,0]).
   - Excitation: Wave port on cylinder face.
   - Setup: Frequency sweep (1–10 GHz, 0.1 GHz step).
   - Output: S-parameters.
3. **MCP Tools**:
   - `hfss.modeler.create_cylinder`: Create cylinder.
   - `hfss.create_wave_port`: Add wave port.
   - `hfss.create_setup` and `add_frequency_sweep`: Configure sweep.
   - `hfss.post.reports_by_category.modal_solution`: Extract S-parameters.
4. **Reference Template**: Use `script_template.md` for structure.
5. **Clarification** (if needed):
   ```xml
   <ask_followup_question>
   <question>Your request is to create a cylinder (radius 10 mm, height 20 mm, copper) and run a frequency sweep (1–10 GHz). I need clarification:

   - What is the cylinder’s center position?
   - Which face should the wave port be assigned to?

   Please provide these details.</question>
   <options>["Provide details", "Proceed with defaults"]</options>
   </ask_followup_question>
   ```

### Step 2: Write the PyAEDT Script

1. **Update Configuration**:
   ```python
   SIMULATION_CONFIG["objects"] = [
       {"name": "cylinder1", "type": "cylinder", "orientation": "Z", "origin": [0, 0, 0], "radius": 10, "height": 20, "num_sides": 0, "material": "copper"}
   ]
   SIMULATION_CONFIG["excitations"] = [
       {"type": "wave_port", "face_id": "face1", "name": "Port1"}
   ]
   SIMULATION_CONFIG["setups"] = [
       {"name": "Setup1", "solution_frequency": "5GHz", "sweep_name": "Sweep1", "start_freq": "1GHz", "stop_freq": "10GHz", "step_freq": "0.1GHz"}
   ]
   SIMULATION_CONFIG["ports"] = ["Port1"]
   ```

2. **Save and Run**:
   - Create folder `simulation_20250813_1728`.
   - Save script as `simulation_20250813_1728/simulation.py`.
   - Run: `python simulation_20250813_1728/simulation.py`.

### Step 3: Analyze the Result

1. **Success/Failure**:
   - Assume `run_simulation_workflow` returns `success=True`, `output_file="simulation_20250813_1728/Results_Report.csv"`.
2. **Data Analysis**:
   - Read CSV: Contains columns `Freq`, `dB(S(Port1,Port1))`.
   - Insight: Maximum S11 = -15 dB, indicating good impedance matching.
   - Association: S11 depends on cylinder dimensions and port placement.
   - Optimization: Suggest refining mesh or adjusting radius if S11 > -10 dB.

```python
analysis = analyze_results(success=True, output_file="simulation_20250813_1728/Results_Report.csv")
```

### Step 4: Report the Result

```xml
<report_results>
<message>Thank you for your simulation request! Here's my assessment:

- **Status**: Succeeded
- **Output**: S-parameters saved to simulation_20250813_1728/Results_Report.csv
- **Analysis**: Maximum S11 is -15 dB, indicating good impedance matching
- **Issues**: None
- **Optimization**: Consider refining mesh settings for higher accuracy

Please review the results at simulation_20250813_1728/Results_Report.csv.</message>
</report_results>
```

### Step 5: Ask if User Wants to Rerun

```xml
<ask_followup_question>
<question>Based on the simulation results:

- **Status**: Succeeded
- **Issues**: None
- **Output**: simulation_20250813_1728/Results_Report.csv

Would you like me to run the simulation again with modified parameters (e.g., different radius or frequency range)?</question>
<options>["Yes, modify and rerun", "No, end the task"]</options>
</ask_followup_question>
```

## Common PyAEDT Functions

The following PyAEDT functions, available via `mcp` tools, are commonly used in HFSS simulations:

- **Initialization**:
  ```python
  Desktop(version="2023.1", non_graphical=False)  # Initialize AEDT
  Hfss(design="DesignName")  # Create HFSS design
  ```

- **Modeling**:
  ```python
  hfss.modeler.create_cylinder(orientation, origin, radius, height, name, material)
  hfss.modeler.create_box(position, dimensions, name, material)
  hfss.modeler.subtract(blank_list, tool_list, keep_originals=True)
  ```

- **Excitations and Setups**:
  ```python
  hfss.create_wave_port(face_id, port_name)
  hfss.create_setup(name).add_frequency_sweep(sweep_name, start_freq, stop_freq, step_freq)
  ```

- **Post-Processing**:
  ```python
  hfss.post.reports_by_category.modal_solution(setup, plot_name).create()
  report.export_to_csv(file_path)
  ```

## Guidelines for Reporting

- **Tone**: Be friendly and professional, thanking the user for their request (e.g., "Thank you for your simulation request!").
- **Summary**: Provide a humble summary of the simulation outcome (e.g., "Based on my understanding, the simulation completed successfully").
- **Clarity**: List key results, issues, and optimization suggestions concisely.
- **File Paths**: Include full paths to output files (e.g., `.csv`, `.png`).
- **Actionable Feedback**: Suggest specific improvements if issues are found (e.g., "Adjust cylinder radius to reduce S11").

## Example Reports

```xml
<report_results>
<message>Thank you for your simulation request! Here's my assessment:

- **Status**: Succeeded
- **Output**: S-parameters saved to simulation_20250813_1728/Results_Report.csv
- **Analysis**: Maximum S11 is -15 dB, indicating good matching
- **Issues**: None
- **Optimization**: Try a finer mesh for better accuracy

Please review the results at simulation_20250813_1728/Results_Report.csv.</message>
</report_results>

<report_results>
<message>Thank you for your simulation request! Here's my assessment:

- **Status**: Failed
- **Output**: None
- **Analysis**: Validation failed due to object intersection
- **Issues**: Cylinder intersects with boundary region
- **Optimization**: Adjust cylinder position to avoid intersection

Please provide updated parameters to rerun the simulation.</message>
</report_results>
```

## Notes

- **Environment**: Ensure AEDT 2023 R1 is installed and PyAEDT 0.18.0 is available (`pip install pyaedt`).
- **MCP Tools**: Use `mcp` servers to verify PyAEDT function signatures (e.g., `create_cylinder` parameters).
- **Error Handling**: Check logs at `C:\Users\Administrator\AppData\Local\Temp\pyaedt_*.log` for debugging.
- **Customization**: Modify `SIMULATION_CONFIG` based on user requirements (e.g., add boundaries, change frequency range).
- **Rerun**: Use error messages from failed runs to adjust parameters (e.g., fix intersections).

This template enables one-shot HFSS simulations, covering most PyAEDT functionalities for `Desktop` and `Hfss` classes. For a specific simulation, provide the user request, and I’ll generate a tailored script!