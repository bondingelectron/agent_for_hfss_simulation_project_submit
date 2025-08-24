"""
HFSS仿真脚本示例
使用PyAEDT创建和运行HFSS仿真
"""

import os
import logging
from ansys.aedt.core import Hfss

# 配置日志记录
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('hfss_simulation.log'),
        logging.StreamHandler()
    ]
)

def create_hfss_simulation():
    """创建HFSS仿真"""
    try:
        # 初始化HFSS会话
        logging.info("初始化HFSS会话...")
        hfss = Hfss(version="2023.1", non_graphical=False, new_desktop=True)
        logging.info("HFSS会话初始化成功")
        
        # 设置单位
        hfss.modeler.model_units = "mm"
        logging.info("设置模型单位为毫米")
        
        # 创建项目目录
        project_dir = os.path.join(os.getcwd(), "hfss_simulation_project")
        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
        
        # 创建几何体 - 圆柱形天线
        logging.info("创建圆柱形天线...")
        antenna = hfss.modeler.create_cylinder(
            orientation="Z",
            origin=[0, 0, 0],
            radius=5.0,    # 5mm半径
            height=20.0,   # 20mm高度
            name="Antenna",
            material="copper"
        )
        
        # 创建地面平面
        logging.info("创建地面平面...")
        ground = hfss.modeler.create_box(
            origin=[-20, -20, -1],
            sizes=[40, 40, 1],
            name="GroundPlane",
            material="pec"  # 理想电导体
        )
        
        # 创建空气区域
        logging.info("创建空气区域...")
        air_region = hfss.modeler.create_box(
            origin=[-30, -30, -10],
            sizes=[60, 60, 40],
            name="AirRegion",
            material="air"
        )
        
        # 分配辐射边界条件
        logging.info("分配辐射边界条件...")
        hfss.assign_radiation_boundary_to_objects(air_region)
        
        # 创建集总端口（馈电点）
        logging.info("创建集总端口...")
        port = hfss.lumped_port(
            assignment=antenna.faces[0],  # 使用天线底部面
            reference=ground,
            impedance=50,
            name="FeedPort"
        )
        
        # 创建仿真设置
        logging.info("创建仿真设置...")
        setup = hfss.create_setup(name="AntennaSetup")
        setup.solution_frequency = "2.4GHz"
        setup.maximum_passes = 15
        setup.minimum_converged_passes = 3
        setup.basis_order = 1  # 一阶基函数
        
        # 创建频率扫描
        logging.info("创建频率扫描...")
        sweep = setup.create_frequency_sweep(
            name="FrequencySweep",
            start_frequency=1.0,
            stop_frequency=4.0,
            num_of_freq_points=51,  # 51个频率点
            unit="GHz",
            sweep_type="Discrete"
        )
        
        # 保存项目
        project_path = os.path.join(project_dir, "antenna_simulation.aedt")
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
        
        # 运行仿真（可选）
        # logging.info("运行仿真...")
        # hfss.analyze()
        # logging.info("仿真完成")
        
        # 提取结果（可选）
        # logging.info("提取S参数...")
        # if hfss.excitations:
        #     port_name = hfss.excitations[0]
        #     report = hfss.post.create_report(
        #         expressions=[f"dB(S({port_name},{port_name}))"],
        #         report_category="Modal Solution Data",
        #         plot_type="Rectangular Plot",
        #         plot_name="S11_Plot"
        #     )
        #     # 导出结果
        #     hfss.post.export_report_to_csv(project_dir=project_dir, plot_name="S11_Plot")
        #     logging.info("结果已导出")
        
        return hfss, project_path
        
    except Exception as e:
        logging.error(f"创建HFSS仿真时出错: {str(e)}")
        raise

def main():
    """主函数"""
    try:
        logging.info("开始HFSS仿真脚本...")
        hfss, project_path = create_hfss_simulation()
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
