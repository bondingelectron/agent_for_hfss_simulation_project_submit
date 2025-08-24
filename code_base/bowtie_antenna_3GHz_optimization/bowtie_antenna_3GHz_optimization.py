import os
import logging
import numpy as np
from ansys.aedt.core import Hfss

# 配置日志记录
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bowtie_optimization.log'),
        logging.StreamHandler()
    ]
)

def calculate_bandwidth(s11_data, threshold_db=-10):
    """计算带宽百分比"""
    try:
        frequencies = s11_data[0]
        s11_values = s11_data[1]
        
        # 找到S11低于阈值的频率点
        below_threshold = np.array(s11_values) < threshold_db
        
        if not np.any(below_threshold):
            return 0.0
        
        # 找到最低和最高频率
        valid_indices = np.where(below_threshold)[0]
        min_freq = frequencies[valid_indices[0]]
        max_freq = frequencies[valid_indices[-1]]
        
        # 计算中心频率和带宽百分比
        center_freq = (min_freq + max_freq) / 2
        bandwidth = max_freq - min_freq
        bandwidth_percent = (bandwidth / center_freq) * 100
        
        return bandwidth_percent
        
    except Exception as e:
        logging.error(f"带宽计算错误: {str(e)}")
        return 0.0

def create_bowtie_antenna_3GHz():
    """创建3GHz bowtie天线设计并进行优化"""
    try:
        # 初始化HFSS会话
        logging.info("初始化HFSS会话...")
        hfss = Hfss(version="2023.1", non_graphical=False, new_desktop=True)
        logging.info("HFSS会话初始化成功")
        
        # 设置单位
        hfss.modeler.model_units = "mm"
        logging.info("设置模型单位为毫米")
        
        # 创建项目目录
        project_dir = os.path.join(os.getcwd(), "bowtie_antenna_3GHz_optimization")
        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
        
        # 定义设计变量
        logging.info("定义设计变量...")
        hfss["arm_length"] = "15mm"      # 臂长
        hfss["flare_angle"] = "60deg"    # 张角
        hfss["gap_width"] = "2mm"        # 馈电间隙宽度
        
        # 创建bowtie天线的两个三角形臂（全金属）
        logging.info("创建bowtie天线臂...")
        
        # 臂1 - 使用简单的三角形形状
        arm1_points = [
            [0, 0, 0],                          # 中心点
            ["-arm_length/2", "-arm_length/4", 0],   # 左下点
            ["-arm_length/2", "arm_length/4", 0],    # 左上点
            [0, 0, 0]                           # 回到中心点，闭合三角形
        ]
        arm1 = hfss.modeler.create_polyline(
            points=arm1_points,
            cover_surface=True,
            name="Arm1",
            material="pec"
        )
        
        # 臂2 - 使用简单的三角形形状
        arm2_points = [
            [0, 0, 0],                          # 中心点
            ["arm_length/2", "-arm_length/4", 0],    # 右下点
            ["arm_length/2", "arm_length/4", 0],     # 右上点
            [0, 0, 0]                           # 回到中心点，闭合三角形
        ]
        arm2 = hfss.modeler.create_polyline(
            points=arm2_points,
            cover_surface=True,
            name="Arm2",
            material="pec"
        )
        
        # 创建馈电点
        logging.info("创建馈电点...")
        # 负极馈电点 (连接臂1)
        feed_neg = hfss.modeler.create_rectangle(
            orientation="XY",
            origin=["-gap_width/2", "-0.5", 0],
            sizes=["gap_width/2", "1"],
            name="FeedNegative",
            material="pec"
        )
        
        # 正极馈电点 (连接臂2)
        feed_pos = hfss.modeler.create_rectangle(
            orientation="XY",
            origin=["0", "-0.5", 0],
            sizes=["gap_width/2", "1"],
            name="FeedPositive",
            material="pec"
        )
        
        # 创建空气区域
        logging.info("创建空气区域...")
        air_region = hfss.modeler.create_box(
            origin=["-arm_length*1.5", "-arm_length*1.5", "-arm_length"],
            sizes=["arm_length*3", "arm_length*3", "arm_length*2"],
            name="AirRegion",
            material="air"
        )
        
        # 分配辐射边界条件
        logging.info("分配辐射边界条件...")
        hfss.assign_radiation_boundary_to_objects(air_region)
        
        # 创建集总端口
        logging.info("创建集总端口...")
        port_sheet = hfss.modeler.create_rectangle(
            orientation="XY",
            origin=["-gap_width/2", "-0.5", 0],
            sizes=["gap_width", "1"],
            name="PortSheet",
            material="pec"
        )
        
        port = hfss.lumped_port(
            assignment=port_sheet,
            reference=[arm1, arm2],
            impedance=50,
            name="FeedPort"
        )
        
        # 创建仿真设置
        logging.info("创建仿真设置...")
        setup = hfss.create_setup(name="AntennaSetup")
        setup.solution_frequency = "3GHz"
        setup.maximum_passes = 20
        setup.minimum_converged_passes = 3
        setup.basis_order = 1
        
        # 创建频率扫描
        logging.info("创建频率扫描...")
        sweep = setup.create_frequency_sweep(
            name="FrequencySweep",
            start_frequency=2.0,   # 2GHz
            stop_frequency=4.0,    # 4GHz
            num_of_freq_points=201,
            unit="GHz",
            sweep_type="Discrete"
        )
        
        # 保存项目
        project_path = os.path.join(project_dir, "bowtie_antenna_3GHz.aedt")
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

def run_parametric_optimization(hfss):
    """运行参数优化"""
    try:
        logging.info("设置参数优化...")
        
        # 创建参数化分析
        parametric = hfss.parametrics.add("arm_length", 10, 25, 5)  # 臂长从10mm到25mm，步长5mm
        parametric.add_variation("flare_angle", 30, 90, 15)         # 张角从30°到90°，步长15°
        parametric.add_calculation(calculation="dB(S(1,1))", ranges={"Freq": "2.5GHz"})
        parametric.add_calculation(calculation="dB(S(1,1))", ranges={"Freq": "3.0GHz"})
        parametric.add_calculation(calculation="dB(S(1,1))", ranges={"Freq": "3.5GHz"})
        
        logging.info("开始参数扫描...")
        hfss.analyze_setup("AntennaSetup")
        
        # 获取所有参数组合的结果
        results = []
        for arm_len in [10, 15, 20, 25]:
            for flare_ang in [30, 45, 60, 75, 90]:
                hfss["arm_length"] = f"{arm_len}mm"
                hfss["flare_angle"] = f"{flare_ang}deg"
                
                logging.info(f"分析参数: arm_length={arm_len}mm, flare_angle={flare_ang}deg")
                hfss.analyze_setup("AntennaSetup")
                
                # 获取S11参数
                s11_data = hfss.post.get_solution_data(
                    expressions=["dB(S(1,1))"],
                    setup_sweep_name="AntennaSetup : FrequencySweep"
                )
                
                if s11_data:
                    # Get the actual data from solution data
                    frequencies = s11_data.primary_sweep_values
                    s11_values = s11_data.data_real("dB(S(1,1))")  # Get real values
                    
                    bandwidth = calculate_bandwidth([frequencies, s11_values])
                    freq_idx = np.argmin(np.abs(np.array(frequencies) - 3.0))
                    s11_at_3GHz = s11_values[freq_idx] if freq_idx < len(s11_values) else 0
                    
                    results.append({
                        'arm_length': arm_len,
                        'flare_angle': flare_ang,
                        'bandwidth': bandwidth,
                        's11_at_3GHz': s11_at_3GHz
                    })
                    logging.info(f"带宽: {bandwidth:.2f}%")
        
        # 找到最佳带宽配置
        best_config = max(results, key=lambda x: x['bandwidth'])
        logging.info(f"最佳配置: arm_length={best_config['arm_length']}mm, "
                    f"flare_angle={best_config['flare_angle']}deg, "
                    f"带宽={best_config['bandwidth']:.2f}%")
        
        return best_config, results
        
    except Exception as e:
        logging.error(f"参数优化出错: {str(e)}")
        raise

def main():
    """主函数"""
    try:
        logging.info("开始3GHz bowtie天线设计与优化...")
        
        # 创建天线设计
        hfss, project_path = create_bowtie_antenna_3GHz()
        
        # 运行参数优化
        best_config, all_results = run_parametric_optimization(hfss)
        
        # 设置最佳参数
        hfss["arm_length"] = f"{best_config['arm_length']}mm"
        hfss["flare_angle"] = f"{best_config['flare_angle']}deg"
        
        # 运行最终仿真
        logging.info("运行最终仿真...")
        hfss.analyze_setup("AntennaSetup")
        
        # 提取结果
        logging.info("提取仿真结果...")
        s11_data = hfss.post.get_solution_data(
            expressions=["dB(S(1,1))"],
            setup_sweep_name="AntennaSetup : FrequencySweep"
        )
        
        if s11_data:
            # 导出S11参数到CSV
            csv_path = os.path.join(os.path.dirname(project_path), "s11_parameters.csv")
            hfss.post.export_report_to_csv(
                project_dir=os.path.dirname(project_path),
                plot_name="S11_Plot"
            )
            logging.info(f"S11参数已导出到: {csv_path}")
            
            # 导出S11图表
            image_path = os.path.join(os.path.dirname(project_path), "s11_plot.jpg")
            hfss.post.export_report_to_jpg(
                project_path=os.path.dirname(project_path),
                plot_name="S11_Plot"
            )
            logging.info(f"S11图表已导出到: {image_path}")
        
        # 保存优化结果
        result_path = os.path.join(os.path.dirname(project_path), "optimization_results.txt")
        with open(result_path, 'w') as f:
            f.write("Bowtie Antenna Optimization Results\n")
            f.write("="*50 + "\n")
            f.write(f"Best Configuration:\n")
            f.write(f"  Arm Length: {best_config['arm_length']}mm\n")
            f.write(f"  Flare Angle: {best_config['flare_angle']}deg\n")
            f.write(f"  Bandwidth: {best_config['bandwidth']:.2f}%\n")
            f.write(f"  S11 at 3GHz: {best_config['s11_at_3GHz']:.2f} dB\n\n")
            
            f.write("All Results:\n")
            for result in all_results:
                f.write(f"Arm Length: {result['arm_length']}mm, "
                       f"Flare Angle: {result['flare_angle']}deg, "
                       f"Bandwidth: {result['bandwidth']:.2f}%, "
                       f"S11 at 3GHz: {result['s11_at_3GHz']:.2f} dB\n")
        
        logging.info(f"优化结果已保存到: {result_path}")
        
        # 释放资源
        hfss.release_desktop()
        logging.info("HFSS会话已释放")
        
        return best_config, all_results
        
    except Exception as e:
        logging.error(f"脚本执行失败: {str(e)}")
        raise

if __name__ == "__main__":
    main()
