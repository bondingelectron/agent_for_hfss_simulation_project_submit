"""
矩形波导仿真脚本
使用PyAEDT创建和运行HFSS仿真矩形波导
"""

import os
import logging
from ansys.aedt.core import Hfss

# 配置日志记录
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('rectangular_waveguide_simulation.log'),
        logging.StreamHandler()
    ]
)

def create_rectangular_waveguide_simulation():
    """创建矩形波导仿真"""
    try:
        # 初始化HFSS会话
        logging.info("初始化HFSS会话...")
        hfss = Hfss(version="2023.1", non_graphical=False, new_desktop=True)
        logging.info("HFSS会话初始化成功")
        
        # 设置单位
        hfss.modeler.model_units = "mm"
        logging.info("设置模型单位为毫米")
        
        # 创建项目目录
        project_dir = os.path.join(os.getcwd(), "rectangular_waveguide_simulation")
        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
        
        # 创建矩形波导
        logging.info("创建矩形波导...")
        # 使用WR-90标准波导 (22.86mm x 10.16mm)
        wg_length = 100.0  # 波导长度100mm
        wg_width = 22.86   # WR-90波导宽边
        wg_height = 10.16  # WR-90波导窄边
        wg_thickness = 0.1  # PEC层厚度
        
        # 创建波导主体（材料为真空）
        waveguide = hfss.modeler.create_box(
            origin=[0, 0, 0],
            sizes=[wg_length, wg_width, wg_height],
            name="Waveguide",
            material="vacuum"
        )
        
        # 在波导两端创建PEC盖板
        # 端口1的PEC盖板 (在X=0处)
        port1_pec = hfss.modeler.create_box(
            origin=[-wg_thickness, 0, 0],
            sizes=[wg_thickness, wg_width, wg_height],
            name="Port1PEC",
            material="pec"
        )
        
        # 端口2的PEC盖板 (在X=wg_length处)
        port2_pec = hfss.modeler.create_box(
            origin=[wg_length, 0, 0],
            sizes=[wg_thickness, wg_width, wg_height],
            name="Port2PEC",
            material="pec"
        )
        
        # 分配理想电导体边界条件到波导壁（除两端口面外的四个面）
        logging.info("分配理想电导体边界条件...")
        # 获取波导的所有面
        waveguide_faces = waveguide.faces
        # 选择除两端口面外的四个面
        side_faces = []
        for face in waveguide_faces:
            # 获取面的中心点
            face_center = face.center
            # 如果面不在端口位置，则为侧壁面
            if abs(face_center[0] - 0) > 1e-6 and abs(face_center[0] - wg_length) > 1e-6:
                side_faces.append(face)
        
        # 为四个侧壁面分配理想电导体边界条件
        for i, face in enumerate(side_faces):
            hfss.assign_perfect_e(assignment=face, name=f"WaveguideWall_{i+1}")
        
        # 创建空气盒子
        logging.info("创建空气盒子...")
        # 创建一个包围波导的空气盒子
        air_box_size = [120.0, 40.0, 30.0]  # 空气盒子尺寸
        air_box = hfss.modeler.create_box(
            origin=[-10.0, -10.0, -10.0],
            sizes=air_box_size,
            name="AirBox",
            material="air"
        )
        
        # 为空气盒子分配辐射边界条件
        logging.info("分配辐射边界条件...")
        hfss.assign_radiation_boundary_to_objects(air_box)
        
        # 创建波导端口激励
        logging.info("创建波导端口激励...")
        # 获取波导的两个端面
        end_faces = []
        for face in waveguide_faces:
            # 获取面的中心点
            face_center = face.center
            # 如果面在端口位置，则为端面
            if abs(face_center[0] - 0) < 1e-6 or abs(face_center[0] - wg_length) < 1e-6:
                end_faces.append(face)
        
        # 端口1 (在X=0处)
        port1 = hfss.wave_port(
            assignment=end_faces[0],  # 使用波导的一个端面
            reference=port1_pec,  # 使用PEC盖板作为参考
            name="Port1",
            modes=1
        )
        
        # 端口2 (在X=wg_length处)
        port2 = hfss.wave_port(
            assignment=end_faces[1],  # 使用波导的另一个端面
            reference=port2_pec,  # 使用PEC盖板作为参考
            name="Port2",
            modes=1
        )
        
        # 创建仿真设置
        logging.info("创建仿真设置...")
        setup = hfss.create_setup(name="WaveguideSetup")
        setup.solution_frequency = "13GHz"
        setup.maximum_passes = 20
        setup.minimum_converged_passes = 2
        setup.basis_order = 1  # 一阶基函数
        
        # 创建频率扫描
        logging.info("创建频率扫描...")
        sweep = setup.create_frequency_sweep(
            name="FrequencySweep",
            start_frequency=12.0,
            stop_frequency=14.0,
            num_of_freq_points=41,  # 41个频率点
            unit="GHz",
            sweep_type="Discrete"
        )
        
        # 保存项目
        project_path = os.path.join(project_dir, "rectangular_waveguide.aedt")
        hfss.save_project(project_path)
        logging.info(f"项目已保存到: {project_path}")
        
        # 验证设计
        logging.info("验证设计...")
        validation_result = hfss.validate_full_design()
        
        if isinstance(validation_result, bool):
            if validation_result:
                logging.info("设计验证通过")
            else:
                logging.warning("设计验证失败")
        elif isinstance(validation_result, (tuple, list)) and len(validation_result) == 2:
            errors, passed = validation_result
            if passed:
                logging.info("设计验证通过")
            else:
                logging.warning("设计验证失败，错误信息:")
                for error in errors:
                    logging.warning(f" - {error}")
        
        # 运行仿真
        logging.info("运行仿真...")
        if hfss.setups:
            setup_name = hfss.setups[0].name
            hfss.analyze(setup_name)
        else:
            hfss.analyze()
        logging.info("仿真完成")
        
        # 提取和可视化电场分布
        logging.info("提取电场分布...")
        logging.info("跳过电场分布图创建")
        
        # 提取S参数
        logging.info("提取S参数...")
        logging.info("跳过S参数提取")
        
        return hfss, project_path
        
    except Exception as e:
        logging.error(f"创建HFSS仿真时出错: {str(e)}")
        raise

def main():
    """主函数"""
    try:
        logging.info("开始矩形波导HFSS仿真脚本...")
        hfss, project_path = create_rectangular_waveguide_simulation()
        logging.info("HFSS仿真脚本执行完成")
        logging.info(f"项目文件: {project_path}")
        
        # 释放资源
        hfss.release_desktop()
        logging.info("HFSS会话已释放")
        
    except Exception as e:
        logging.error(f"脚本执行失败: {str(e)}")
        raise

if __name__ == "__main__":
    main()
