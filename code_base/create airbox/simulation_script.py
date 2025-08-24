from ansys.aedt.core import Hfss
import logging
import os

# 初始化HFSS会话
hfss = Hfss(specified_version="2023.1")

try:
    # 创建圆柱体
    cylinder = hfss.modeler.create_cylinder(
        orientation="Z",
        origin=[0, 0, 0],
        radius=8e-3,  # 8mm转换为米
        height=5e-3,  # 5mm转换为米
        material="copper",
        name="CopperCylinder"
    )
    
    # 创建空气区域(使用默认的辐射边界)
    air_region = hfss.create_open_region(
        frequency='1GHz',
        boundary='Radiation',
        apply_infinite_ground=False,
        gp_axis='-z'
    )
    
    # 设置空气箱尺寸(在圆柱体周围添加20mm边界)
    air_box = hfss.modeler.create_box(
        origin=[
            -20e-3,  # Xmin
            -20e-3,  # Ymin 
            -20e-3   # Zmin
        ],
        sizes=[
            40e-3 + 16e-3,  # X方向(半径8mm*2 + 边界20mm*2)
            40e-3 + 16e-3,  # Y方向
            40e-3 + 5e-3    # Z方向(高度5mm + 边界20mm*2)
        ],
        material="vacuum",
        name="AirBox"
    )
    
    # 保存项目
    project_dir = os.path.abspath(os.path.dirname(__file__))
    hfss.save_project(os.path.join(project_dir, "cylinder_design.aedt"))
    logging.info("项目保存成功: {}".format(project_dir))
    
except Exception as e:
    logging.error("仿真设置失败: {}".format(str(e)))
    raise
    
finally:
    # 释放资源
    hfss.release_desktop()
