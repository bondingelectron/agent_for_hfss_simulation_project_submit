import os
import logging
import math
from ansys.aedt.core import Hfss

# 配置日志记录
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('microstrip_patch_simulation.log'),
        logging.StreamHandler()
    ]
)

def calculate_patch_dimensions(frequency, dielectric_constant, substrate_height):
    """计算微带贴片天线的尺寸"""
    c = 3e8  # 光速 m/s
    freq_hz = frequency * 1e9  # 转换为Hz
    
    # 计算有效介电常数
    if substrate_height == 0:
        effective_epsilon = dielectric_constant
    else:
        # 对于W/h > 1的情况
        W = c / (2 * freq_hz) * math.sqrt(2 / (dielectric_constant + 1))
        effective_epsilon = (dielectric_constant + 1) / 2 + (dielectric_constant - 1) / 2 * (1 + 12 * substrate_height / W) ** (-0.5)
    
    # 计算贴片长度
    L = c / (2 * freq_hz * math.sqrt(effective_epsilon)) - 0.824 * substrate_height * (
        (effective_epsilon + 0.3) * (W/substrate_height + 0.264) / 
        ((effective_epsilon - 0.258) * (W/substrate_height + 0.8))
    )
    
    # 计算贴片宽度
    W = c / (2 * freq_hz) * math.sqrt(2 / (dielectric_constant + 1))
    
    return L * 1000, W * 1000  # 转换为mm

def create_microstrip_patch_antenna():
    """创建微带贴片天线仿真"""
    try:
        logging.info("初始化HFSS会话...")
        hfss = Hfss(version="2023.1", non_graphical=False, new_desktop=True)
        logging.info("HFSS会话初始化成功")
        
        # 设置单位
        hfss.modeler.model_units = "mm"
        logging.info("设置模型单位为毫米")
        
        # 天线参数
        frequency = 2.4  # GHz
        dielectric_constant = 4.4  # FR4介电常数
        substrate_height = 1.6  # mm
        substrate_length = 50  # mm
        substrate_width = 50  # mm
        
        # 计算贴片尺寸
        patch_length, patch_width = calculate_patch_dimensions(frequency, dielectric_constant, substrate_height)
        logging.info(f"计算得到的贴片尺寸: 长度={patch_length:.2f}mm, 宽度={patch_width:.2f}mm")
        
        # 创建基板
        logging.info("创建FR4基板...")
        substrate = hfss.modeler.create_box(
            origin=[0, 0, 0],
            sizes=[substrate_length, substrate_width, substrate_height],
            name="FR4_Substrate",
            material="FR4_epoxy"
        )
        
        # 创建接地板
        logging.info("创建接地板...")
        ground_plane = hfss.modeler.create_box(
            origin=[0, 0, -0.035],  # 35um铜箔厚度
            sizes=[substrate_length, substrate_width, 0.035],
            name="Ground_Plane",
            material="copper"
        )
        
        # 创建贴片
        logging.info("创建贴片...")
        patch_x = (substrate_length - patch_length) / 2
        patch_y = (substrate_width - patch_width) / 2
        patch = hfss.modeler.create_rectangle(
            orientation="XY",
            origin=[patch_x, patch_y, substrate_height],
            sizes=[patch_length, patch_width],
            name="Patch",
            material="copper"
        )
        
        # 创建微带馈线
        logging.info("创建微带馈线...")
        feedline_width = 3.0  # mm (50欧姆微带线宽度)
        feedline_length = 10.0  # mm
        feedline = hfss.modeler.create_rectangle(
            orientation="XY",
            origin=[patch_x + patch_length/2 - feedline_width/2, -feedline_length, substrate_height],
            sizes=[feedline_width, feedline_length],
            name="Feedline",
            material="copper"
        )
        
        # 在合并前获取馈线端面的ID
        logging.info("获取馈线端面信息...")
        feed_face_id = None
        for face in feedline.faces:
            face_center = face.center
            if abs(face_center[1] + feedline_length) < 0.1:  # 找到Y方向最底部的面
                feed_face_id = face.id
                logging.info(f"找到馈线端面，ID: {feed_face_id}")
                break
        
        if not feed_face_id:
            logging.error("找不到馈线边缘面")
            raise Exception("无法找到馈线端面")
        
        # 合并贴片和馈线
        logging.info("合并贴片和馈线...")
        hfss.modeler.unite([patch, feedline], keep_originals=False)
        
        # 创建空气区域
        logging.info("创建空气区域...")
        air_region = hfss.modeler.create_box(
            origin=[-substrate_length/2, -substrate_width/2, -substrate_height],
            sizes=[substrate_length*2, substrate_width*2, substrate_height*4],
            name="Air_Region",
            material="air"
        )
        
        # 分配辐射边界条件
        logging.info("分配辐射边界条件...")
        hfss.assign_radiation_boundary_to_objects(air_region)
        
        # 创建波端口
        logging.info("创建波端口...")
        port = hfss.wave_port(
            assignment=feed_face_id,
            name="Feed_Port",
            impedance=50,
            is_microstrip=True
        )
        logging.info("波端口创建成功")
        
        # 创建仿真设置
        logging.info("创建仿真设置...")
        setup = hfss.create_setup(name="Patch_Setup")
        setup.solution_frequency = f"{frequency}GHz"
        setup.maximum_passes = 10
        setup.minimum_converged_passes = 2
        setup.percent_error = 1.0
        
        # 创建频率扫描
        logging.info("创建频率扫描...")
        sweep = setup.create_frequency_sweep(
            name="Frequency_Sweep",
            start_frequency="1.0GHz",
            stop_frequency="4.0GHz",
            num_of_freq_points=101,
            sweep_type="Interpolating"
        )
        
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
        
        # 保存项目
        project_path = os.path.join(os.getcwd(), "microstrip_patch_antenna.aedt")
        hfss.save_project(project_path)
        logging.info(f"项目已保存到: {project_path}")
        
        # 运行仿真
        logging.info("开始运行仿真...")
        hfss.analyze(setup.name)
        logging.info("仿真完成")
        
        # 创建S参数报告
        logging.info("创建S参数报告...")
        report = hfss.post.create_report(
            expressions=["dB(S(Feed_Port,Feed_Port))"],
            report_category="Modal Solution Data",
            plot_type="Rectangular Plot",
            plot_name="S11_Parameters"
        )
        
        # 导出S参数图像
        image_dir = os.getcwd()
        hfss.post.export_report_to_jpg(project_path=image_dir, plot_name="S11_Parameters")
        logging.info(f"S参数图已导出到目录: {image_dir}")
        
        # 导出S参数数据
        csv_dir = os.getcwd()
        hfss.post.export_report_to_csv(project_dir=csv_dir, plot_name="S11_Parameters")
        logging.info(f"S参数数据已导出到目录: {csv_dir}")
        
        return hfss, project_path
        
    except Exception as e:
        logging.error(f"创建微带贴片天线时出错: {str(e)}")
        raise

def main():
    """主函数"""
    try:
        logging.info("开始微带贴片天线仿真脚本...")
        hfss, project_path = create_microstrip_patch_antenna()
        logging.info("微带贴片天线仿真脚本执行完成")
        logging.info(f"项目文件: {project_path}")
        
        # 释放资源
        hfss.release_desktop()
        logging.info("HFSS会话已释放")
        
    except Exception as e:
        logging.error(f"脚本执行失败: {str(e)}")
        raise

if __name__ == "__main__":
    main()
