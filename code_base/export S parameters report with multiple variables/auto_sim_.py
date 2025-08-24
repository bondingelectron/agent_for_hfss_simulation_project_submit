#open project D:\college activities\18thdachuang\pushing\modelling and simulation part\Project_2.0_crack_auto.aedt            
#create cylinder, coordinate system=Global, center position=(-540, 60, 0)mm, Axis=Z, Radios=12.5mm, Height=5mm, number of segments=0, 将这个圆柱体命名为crack
#保存项目                                      
#本代码是ansys hfss的自动化仿真脚本，可以调整crack的z位置（i）以及厚度（j）并进行仿真。每进行完一次仿真都会将项目保存一次，输出的csv文件保存在D:\college activities\18thdachuang\pushing\modelling and simulation part\results\simulateresults_ver2中
#
#
#
#




    
    #i=20    #圆柱体crack的中心位置的z坐标
    #j=5    #圆柱体crack的厚度


def run_simulation_with_crack(i, j):
    import os
    from ansys.aedt.core import Hfss, Desktop
    #import numpy as np
    import shutil
    import csv
    # 初始化 AEDT
    aedt_version = "2023.1"  # AEDT 版本
    project_path = r"D:\college activities\18thdachuang\pushing\modelling and simulation part\Project_2.0_crack_auto.aedt"
    #project2_path = r"D:\college activities\18thdachuang\pushing\modelling and simulation part\Project_2.0_onlyboneandleg.aedt"
    lock_file = project_path + ".lock"


    # 检查并删除锁文件
    if os.path.exists(lock_file):
        try:
            os.remove(lock_file)
            print(f"Lock file {lock_file} removed.")
        except Exception as e:
            print(f"Error removing lock file: {e}")
            raise

    desktop = Desktop(version=aedt_version, non_graphical=False)


    try:
        # 强制关闭现有 Desktop 会话（避免 PID 冲突）
        #desktop.close_desktop()

        # 打开现有项目
        desktop.load_project(project_path, "HFSSDesign1")

        # 初始化 HFSS，连接到项目中的现有设计（假设为 HFSSDesign1）
        hfss = Hfss()

        # 检查 bone 和 leg 是否存在
        objects = hfss.modeler.object_names
        if "bone" not in objects or "leg" not in objects:
            missing = [obj for obj in ["bone", "leg"] if obj not in objects]
            raise Exception(f"Missing objects: {missing}. Cannot perform subtract operation.")
        """
        封装自动化仿真流程，参数i为crack的z坐标，j为crack的厚度。
        成功返回True，失败返回False。
        """
        
        

        try:
            # 在创建圆柱体crack之前检查crack是否存在，若不存在则创建，若存在则跳过创建过程
            if "crack" not in hfss.modeler.object_names:
                crack = hfss.modeler.create_cylinder(
                    orientation="Z",          # 替换 cs_axis
                    origin=[0, 0, i],        # 替换 position，中心位置 (mm)
                    radius=12.5,              # 半径 (mm)
                    height=j,                 # 高度 (mm)
                    num_sides=0,              # 段数为 0（光滑圆柱）
                    name="crack",
                    material="humanbody"      # 设置材料为自定义的 humanbody
                )
                print("Cylinder 'crack' created.")
            else:
                # 获取现有crack的参数
                crack_obj = hfss.modeler.objects["crack"]
                crack_props = crack_obj.GetPropValues() if hasattr(crack_obj, "GetPropValues") else crack_obj.valid_properties

                # 获取crack的中心z坐标和height
                # 兼容不同属性名
                # crack_props may be a list, not a dict, so handle both cases
                if isinstance(crack_props, dict):
                    crack_origin = crack_props.get("Origin", crack_props.get("Position", [0, 0, 0]))
                    crack_height = crack_props.get("Height", crack_props.get("height", None))
                elif isinstance(crack_props, list):
                    # Try to infer: [origin, height] or similar
                    crack_origin = crack_props[0] if len(crack_props) > 0 else [0, 0, 0]
                    crack_height = crack_props[1] if len(crack_props) > 1 else None
                else:
                    crack_origin = [0, 0, 0]
                    crack_height = None
                crack_z = crack_origin[2] if isinstance(crack_origin, (list, tuple)) else 0

                # 比较参数
                if crack_z == i and crack_height == j:
                    print("Existing 'crack' matches required parameters. Skipping creation.")
                else:
                    print("Existing 'crack' does not match required parameters. Replacing objects...")

                    # 删除crack
                    hfss.modeler.delete("crack")

                    # 重新创建bone和leg
                    # 先删除当前的bone和leg
                    for obj_name in ["bone", "leg"]:
                        if obj_name in hfss.modeler.object_names:
                            hfss.modeler.delete(obj_name)
                    # 创建bone和leg
                    bone = hfss.modeler.create_cylinder(
                        orientation="Z",          # 替换 cs_axis
                        origin=[0, 0.804113983, -70],        # 中心位置 (mm)
                        radius=12.5,              # 半径 (mm)
                        height=450,                 # 高度 (mm)
                        num_sides=0,              # 段数为 0（光滑圆柱）
                        name="bone",
                        material="bone_normal"      # 设置材料为自定义的 bone_normal
                    )
                    print("Cylinder 'bone' created.")
                    leg = hfss.modeler.create_cylinder(
                        orientation="Z",          # 替换 cs_axis
                        origin=[0, 0.804113983, -150],        # 中心位置 (mm)
                        radius=65,              # 半径 (mm)
                        height=600,                 # 高度 (mm)
                        num_sides=0,              # 段数为 0（光滑圆柱）
                        name="leg",
                        material="humanbody"      # 设置材料为自定义的 humanbody
                    )
                    print("Cylinder 'leg' created.")

                    # 创建新的crack
                    crack = hfss.modeler.create_cylinder(
                        orientation="Z",
                        origin=[0, 0, i],
                        radius=12.5,
                        height=j,
                        num_sides=0,
                        name="crack",
                        material="humanbody"
                    )
                    print("Cylinder 'crack' created with updated parameters.")

            # 执行 subtract 操作：先对leg进行减法操作，bone作为工具；再对 bone 和 leg 进行减法操作，使用 crack 作为工具
            # 始终保留原始对象
            try:
                hfss.modeler.subtract(
                    blank_list=["leg"],  # blank parts
                    tool_list=["bone"],         # tool parts
                    keep_originals=True          # 保留原始对象
                )
                print("Subtract operation completed: 'bone' subtracted from 'leg'.")
            except Exception as e:
                print(f"Error during subtract operation: {e}")
                return False
            try:
                hfss.modeler.subtract(
                    blank_list=["bone", "leg"],  # blank parts
                    tool_list=["crack"],         # tool parts
                    keep_originals=True          # 保留原始对象
                )
                print("Subtract operation completed: 'crack' subtracted from 'bone' and 'leg'.")
            except Exception as e:
                print(f"Error during subtract operation: {e}")
                return False

            # 删除现有的所有results
            try:
                existing_results = hfss.post.all_report_names
                if existing_results == []:
                    print("No existing results found.")
                else:
                    for result_name in existing_results:
                        hfss.post.delete_report(result_name)
                    print("All existing results have been deleted.")
            except Exception as e:
                print(f"Error deleting existing results: {e}")
                return False

            # 执行 Validation Check
            try:
                print("Performing design validation...")
                validation_result = hfss.validate_full_design()

                if isinstance(validation_result, bool):
                    if validation_result:
                        print("Validation Check passed. Starting analysis...")
                        hfss.analyze()
                    else:
                        print("Validation Check failed. Errors found (details unavailable).")
                        print("Continuing despite validation errors...")
                elif isinstance(validation_result, (tuple, list)) and len(validation_result) == 2:
                    errors, passed = validation_result
                    if passed:
                        print("Validation Check passed. Starting analysis...")
                        hfss.analyze()
                    else:
                        print("Validation Check failed. Errors found:")
                        for error in errors:
                            print(f" - {error}")
                        print("Continuing despite validation errors...")
                else:
                    print("Unexpected return value from validate_full_design:", validation_result)
                    print("Continuing despite validation errors...")

            except Exception as e:
                print(f"Error during validation: {e}")
                print("Continuing despite validation errors...")

            # 提取全部 S 参数
            try:
                # 获取所有端口名称
                ports = ['d60', 'd180', 'd300', 'g60', 'g180', 'g300', 'z0', 'z120', 'z240']

                # 构造所有 S 参数表达式
                expressions = [f"dB(S({p2},{p1}))" for p1 in ports for p2 in ports]

                # 创建 Modal Solution Data Report（Rectangular Plot）
                # 在report_name中反映i和j的取值
                report_name = f"S_Parameters_Report_z{int(i):03d}_h{int(j):03d}"

                # 创建报告
                hfss.post.create_report(
                    plot_name=report_name,
                    domain="Sweep",
                    expressions=expressions,
                    report_category="Modal Solution Data",
                    plot_type="Rectangular Plot",
                    primary_sweep_variable="Freq",
                    variations={"Freq": ["All"], "$ef": ["All"], "$dlt": ["All"]}
                )

                # 检查报告是否成功创建
                available_reports = hfss.post.all_report_names
                if report_name not in available_reports:
                    print(f"Error: Report '{report_name}' was not created successfully. Aborting.")
                    return False
                else:
                    print(f"Report '{report_name}' created successfully, proceeding...")

                # 导出报告到 CSV，直接导出到 output_file 指定的路径
                output_file = os.path.join(
                    r"D:\college activities\18thdachuang\pushing\modelling and simulation part\results\simulateresults_ver2",
                    f"{report_name}.csv"
                )
                # 导出报告到默认工作路径
                default_csv_path = os.path.join(hfss.working_directory, f"{report_name}.csv")
                hfss.post.export_report_to_csv(plot_name=report_name, project_dir=hfss.working_directory)
                # 移动csv到output_file路径
                shutil.move(default_csv_path, output_file)
                print(f"S-parameters saved to {output_file}")

                # 数据处理：删除第一列（$dlt）为0.5的行
                rows_to_keep = []
                with open(output_file, 'r', newline='', encoding='utf-8') as csvfile:
                    reader = csv.reader(csvfile)
                    header = next(reader)
                    rows_to_keep.append(header)
                    for row in reader:
                        try:
                            # 跳过空行
                            if not row or len(row) == 0:
                                continue
                            # 检查第一列是否为0.5
                            if str(row[0]).strip() == "0.5":
                                continue
                            rows_to_keep.append(row)
                        except Exception as e:
                            # 如果有异常，保留该行
                            rows_to_keep.append(row)

                # 覆盖写回原csv文件
                with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerows(rows_to_keep)
                print(f"Data processed and saved to {output_file}")

            except Exception as e:
                print(f"Error extracting S-parameters: {e}")
                return False

            # 另存项目
            try:
                hfss.save_project()
            except Exception as e:
                print(f"Error saving project: {e}")
                return False

            return True

        except Exception as e:
            print(f"Unexpected error in run_simulation_with_crack: {e}")
            return False
    
    finally:
    # 释放 AEDT 资源（简化调用）
        desktop.release_desktop()
        print("done")

    
i_list = [-20, 30, 80, 130, 180, 230, 280, 330]   #圆柱体crack的中心位置的z坐标   
i=330
#j_list1 = [2,4,6,8,10,12,14,16,18,20]
#j_list2 = [1,3,5,7,9,11,13,15,17,19]   #圆柱体crack的厚度mm
j_list = [2,4,6,8,10,12,14,16,18,20]
for j in j_list:
    print(f"i={i}, j={j}")
    run_simulation_with_crack(i, j)





