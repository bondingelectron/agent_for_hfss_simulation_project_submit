import os
import logging
from ansys.aedt.core import Hfss

# 配置日志记录
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('buaa_modeling.log'),
        logging.StreamHandler()
    ]
)

def create_buaa_letters():
    """创建BUAA字母的3D模型"""
    try:
        # 初始化HFSS会话
        logging.info("初始化HFSS会话...")
        hfss = Hfss(version="2023.1", non_graphical=False, new_desktop=True)
        logging.info("HFSS会话初始化成功")
        
        # 设置单位
        hfss.modeler.model_units = "mm"
        logging.info("设置模型单位为毫米")
        
        # 创建项目目录
        project_dir = os.path.join(os.getcwd(), "BUAA_modeling")
        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
        
        # 字母B的创建
        logging.info("创建字母B...")
        # B的左半部分（矩形）
        b_left = hfss.modeler.create_box(
            origin=[0, 0, 0],
            sizes=[5, 30, 5],
            name="B_Left",
            material="vacuum"
        )
        
        # B的上半圆（调整位置避免相交）
        b_top_circle = hfss.modeler.create_cylinder(
            orientation="Z",
            origin=[10, 20, 0],
            radius=5,
            height=5,
            name="B_Top_Circle",
            material="vacuum"
        )
        
        # B的下半圆（调整位置避免相交）
        b_bottom_circle = hfss.modeler.create_cylinder(
            orientation="Z",
            origin=[10, 5, 0],
            radius=5,
            height=5,
            name="B_Bottom_Circle",
            material="vacuum"
        )
        
        # 字母U的创建
        logging.info("创建字母U...")
        # U的左竖线
        u_left = hfss.modeler.create_box(
            origin=[20, 0, 0],
            sizes=[5, 30, 5],
            name="U_Left",
            material="vacuum"
        )
        
        # U的右竖线
        u_right = hfss.modeler.create_box(
            origin=[50, 0, 0],
            sizes=[5, 30, 5],
            name="U_Right",
            material="vacuum"
        )
        
        # U的底横线
        u_bottom = hfss.modeler.create_box(
            origin=[25, 0, 0],
            sizes=[25, 5, 5],
            name="U_Bottom",
            material="vacuum"
        )
        
        # 字母A的创建（创建两个A）
        logging.info("创建字母A...")
        # 第一个A
        # A的左斜线
        a1_left = hfss.modeler.create_box(
            origin=[65, 0, 0],
            sizes=[5, 30, 5],
            name="A1_Left",
            material="vacuum"
        )
        
        # A的右斜线
        a1_right = hfss.modeler.create_box(
            origin=[90, 0, 0],
            sizes=[5, 30, 5],
            name="A1_Right",
            material="vacuum"
        )
        
        # A的横线
        a1_cross = hfss.modeler.create_box(
            origin=[70, 15, 0],
            sizes=[20, 5, 5],
            name="A1_Cross",
            material="vacuum"
        )
        
        # 第二个A
        # A的左斜线
        a2_left = hfss.modeler.create_box(
            origin=[110, 0, 0],
            sizes=[5, 30, 5],
            name="A2_Left",
            material="vacuum"
        )
        
        # A的右斜线
        a2_right = hfss.modeler.create_box(
            origin=[135, 0, 0],
            sizes=[5, 30, 5],
            name="A2_Right",
            material="vacuum"
        )
        
        # A的横线
        a2_cross = hfss.modeler.create_box(
            origin=[115, 15, 0],
            sizes=[20, 5, 5],
            name="A2_Cross",
            material="vacuum"
        )
        
        # 创建空气区域包围所有字母
        logging.info("创建空气区域...")
        air_region = hfss.modeler.create_box(
            origin=[-10, -10, -10],
            sizes=[150, 50, 25],
            name="AirRegion",
            material="air"
        )
        
        # 保存项目
        project_path = os.path.join(project_dir, "BUAA_modeling.aedt")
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
        logging.error(f"创建BUAA字母时出错: {str(e)}")
        raise

def main():
    """主函数"""
    try:
        logging.info("开始创建BUAA字母...")
        hfss, project_path = create_buaa_letters()
        logging.info("BUAA字母创建完成")
        logging.info(f"项目文件: {project_path}")
        
        # 释放资源
        hfss.release_desktop()
        logging.info("HFSS会话已释放")
        
    except Exception as e:
        logging.error(f"脚本执行失败: {str(e)}")
        raise

if __name__ == "__main__":
    main()
