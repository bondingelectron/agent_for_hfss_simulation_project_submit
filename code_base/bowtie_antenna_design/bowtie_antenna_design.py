import os
import logging
from ansys.aedt.core import Hfss

# 配置日志记录
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bowtie_simulation.log'),
        logging.StreamHandler()
    ]
)

def create_bowtie_antenna():
    """创建bowtie天线设计"""
    try:
        # 初始化HFSS会话
        logging.info("初始化HFSS会话...")
        hfss = Hfss(version="2023.1", non_graphical=False, new_desktop=True)
        logging.info("HFSS会话初始化成功")
        
        # 设置单位
        hfss.modeler.model_units = "mm"
        logging.info("设置模型单位为毫米")
        
        # 创建项目目录
        project_dir = os.path.join(os.getcwd(), "bowtie_antenna_design")
        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
        
        # 设置材料
        logging.info("设置材料...")
        # FR4材料参数
        fr4_material = hfss.materials["FR4_epoxy"]
        fr4_material.permittivity = 4.4
        fr4_material.dielectric_loss_tangent = 0.02
        
        # 创建介质基板 (30mm x 30mm x 1.5mm)
        logging.info("创建介质基板...")
        substrate = hfss.modeler.create_box(
            origin=[-15, -15, 0],
            sizes=[30, 30, 1.5],
            name="Substrate",
            material="FR4_epoxy"
        )
        
        # 创建bowtie天线的两个三角形臂
        # 臂1
        logging.info("创建bowtie天线臂1...")
        arm1_points = [
            [0, 0, 1.5],      # 中心点
            [-12, -5, 1.5],   # 左下点
            [-12, 5, 1.5],    # 左上点
            [0, 0, 1.5]       # 回到中心点，闭合三角形
        ]
        arm1 = hfss.modeler.create_polyline(
            points=arm1_points,
            cover_surface=True,
            name="Arm1",
            material="pec"
        )
        
        # 臂2
        logging.info("创建bowtie天线臂2...")
        arm2_points = [
            [0, 0, 1.5],      # 中心点
            [12, -5, 1.5],    # 右下点
            [12, 5, 1.5],     # 右上点
            [0, 0, 1.5]       # 回到中心点，闭合三角形
        ]
        arm2 = hfss.modeler.create_polyline(
            points=arm2_points,
            cover_surface=True,
            name="Arm2",
            material="pec"
        )
        
        # 创建馈电点 (50Ω同轴线)
        logging.info("创建馈电点...")
        # 负极馈电点 (连接臂1)
        feed_neg = hfss.modeler.create_cylinder(
            orientation="Z",
            origin=[-1, 0, 1.5],
            radius=0.5,
            height=0.1,
            name="FeedNegative",
            material="pec"
        )
        
        # 正极馈电点 (连接臂2)
        feed_pos = hfss.modeler.create_cylinder(
            orientation="Z",
            origin=[1, 0, 1.5],
            radius=0.5,
            height=0.1,
            name="FeedPositive",
            material="pec"
        )
        
        # 创建空气区域
        logging.info("创建空气区域...")
        air_region = hfss.modeler.create_box(
            origin=[-50, -50, -10],
            sizes=[100, 100, 30],
            name="AirRegion",
            material="air"
        )
        
        # 分配辐射边界条件
        logging.info("分配辐射边界条件...")
        hfss.assign_radiation_boundary_to_objects(air_region)
        
        # 创建集总端口（馈电点）
        logging.info("创建集总端口...")
        # 创建一个连接两个馈电点的矩形面作为端口
        port_points = [
            [-1, -0.5, 1.5],
            [-1, 0.5, 1.5],
            [1, 0.5, 1.5],
            [1, -0.5, 1.5],
            [-1, -0.5, 1.5]
        ]
        port_sheet = hfss.modeler.create_polyline(
            points=port_points,
            cover_surface=True,
            name="PortSheet",
            material="pec"
        )
        
        port = hfss.lumped_port(
            assignment=port_sheet,
            reference=substrate,
            impedance=50,
            name="FeedPort"
        )
        
        # 创建仿真设置
        logging.info("创建仿真设置...")
        setup = hfss.create_setup(name="AntennaSetup")
        setup.solution_frequency = "1GHz"
        setup.maximum_passes = 20
        setup.minimum_converged_passes = 3
        setup.basis_order = 1
        
        # 创建频率扫描
        logging.info("创建频率扫描...")
        sweep = setup.create_frequency_sweep(
            name="FrequencySweep",
            start_frequency=0.391,  # 391MHz
            stop_frequency=4.0,     # 4GHz
            num_of_freq_points=101,
            unit="GHz",
            sweep_type="Discrete"
        )
        
        # 保存项目
        project_path = os.path.join(project_dir, "bowtie_antenna.aedt")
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
        
        return hfss, project_path
        
    except Exception as e:
        logging.error(f"创建bowtie天线时出错: {str(e)}")
        raise

def main():
    """主函数"""
    try:
        logging.info("开始bowtie天线设计...")
        hfss, project_path = create_bowtie_antenna()
        logging.info("bowtie天线设计完成")
        logging.info(f"项目文件: {project_path}")
        
        # 释放资源
        hfss.release_desktop()
        logging.info("HFSS会话已释放")
        
    except Exception as e:
        logging.error(f"脚本执行失败: {str(e)}")
        raise

if __name__ == "__main__":
    main()
