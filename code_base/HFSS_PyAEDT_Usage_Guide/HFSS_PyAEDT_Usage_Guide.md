# 使用PyAEDT编写HFSS仿真脚本指南

## 1. PyAEDT简介

PyAEDT是Ansys Electronics Desktop (AEDT)的Python API，它允许用户通过Python脚本自动化AEDT中的各种操作，包括HFSS仿真。

## 2. 基本环境设置

### 初始化HFSS会话
```python
from ansys.aedt.core import Hfss

# 创建HFSS实例
hfss = Hfss(version="2023.1", non_graphical=False, new_desktop=True)
```

### 设置单位
```python
hfss.modeler.model_units = "mm"  # 设置模型单位为毫米
```

## 3. 基本建模操作

### 创建基本几何体
```python
# 创建圆柱体
cylinder = hfss.modeler.create_cylinder(
    orientation="Z",
    origin=[0, 0, 0],
    radius=10.0,
    height=20.0,
    name="Cylinder1",
    material="copper"
)

# 创建长方体
box = hfss.modeler.create_box(
    origin=[-10, -10, 0],
    sizes=[20, 20, 5],
    name="Box1",
    material="FR4_epoxy"
)
```

### 创建多边形
```python
points = [
    [0, 0, 0],
    [10, 0, 0],
    [10, 10, 0],
    [0, 10, 0]
]
polyline = hfss.modeler.create_polyline(
    points=points,
    close_surface=True,
    name="Polyline1",
    material="pec"
)
```

## 4. 边界条件和激励设置

### 分配边界条件
```python
# 分配完美电导体边界
hfss.assign_perfect_e(
    faces=["Face1"],
    name="PEC1"
)

# 分配辐射边界
hfss.assign_radiation_boundary_to_objects(air_region)
```

### 创建端口
```python
# 创建波端口
hfss.create_wave_port(
    face_id="Face1",
    port_name="Port1",
    modes=1
)

# 创建集总端口（馈电点）
logging.info("创建集总端口...")
port = hfss.lumped_port(
    assignment=antenna.faces[0],  # 使用天线底部面
    reference=ground,
    impedance=50,
    name="FeedPort"
)
```

## 5. 设置仿真参数

### 创建仿真设置
```python
# 创建仿真设置
setup = hfss.create_setup(name="MySetup")
setup.solution_frequency = "2.4GHz"
setup.maximum_passes = 10
setup.minimum_converged_passes = 2
```

### 创建频率扫描
```python
# 创建频率扫描
sweep = setup.create_frequency_sweep(
    name="Sweep1",
    start_frequency=1.0,
    stop_frequency=5.0,
    num_of_freq_points=101,
    unit="GHz",
    sweep_type="Discrete"
)
```

## 6. 验证和运行仿真

### 验证设计
```python
# 验证设计
validation_result = hfss.validate_full_design()
if validation_result:
    print("设计验证通过")
else:
    print("设计验证失败")
```

### 运行仿真
```python
# 运行仿真
hfss.analyze()
```

## 7. 结果提取和后处理

### 提取S参数
```python
# 创建S参数报告
report = hfss.post.create_report(
    expressions=["dB(S(1,1))", "dB(S(2,1))"],
    report_category="Modal Solution Data",
    plot_type="Rectangular Plot",
    plot_name="SParameters"
)
```

### 导出结果
```python
# 导出CSV文件
hfss.post.export_report_to_csv(project_dir="output", plot_name="SParameters")

# 导出图像
hfss.post.export_report_to_jpg(project_path="output", plot_name="SParameters")
```

## 8. 完整示例脚本

```python
import os
from ansys.aedt.core import Hfss

# 初始化HFSS会话
hfss = Hfss(version="2023.1", non_graphical=False, new_desktop=True)

try:
    # 设置单位
    hfss.modeler.model_units = "mm"
    
    # 创建几何体
    cylinder = hfss.modeler.create_cylinder(
        orientation="Z",
        origin=[0, 0, 0],
        radius=10.0,
        height=20.0,
        name="Cylinder1",
        material="copper"
    )
    
    # 创建空气区域
    air_region = hfss.modeler.create_air_region(
        x_pos=50, x_neg=50,
        y_pos=50, y_neg=50, 
        z_pos=30, z_neg=30
    )
    
    # 分配边界条件
    hfss.assign_radiation_boundary_to_objects(air_region)
    
    # 创建仿真设置
    setup = hfss.create_setup(name="MySetup")
    setup.solution_frequency = "2.4GHz"
    setup.maximum_passes = 10
    
    # 创建频率扫描
    sweep = setup.create_frequency_sweep(
        name="Sweep1",
        start_frequency=1.0,
        stop_frequency=5.0,
        num_of_freq_points=101,
        unit="GHz",
        sweep_type="Discrete"
    )
    
    # 保存项目
    project_path = os.path.join(os.getcwd(), "my_project.aedt")
    hfss.save_project(project_path)
    
    # 验证设计
    validation_result = hfss.validate_full_design()
    if validation_result:
        print("设计验证通过")
        # 运行仿真
        hfss.analyze()
        print("仿真完成")
    else:
        print("设计验证失败")
        
finally:
    # 释放资源
    hfss.release_desktop()
```

## 9. 最佳实践

1. **错误处理**：始终使用try-except块来处理可能的异常
2. **资源管理**：确保在finally块中释放AEDT资源
3. **日志记录**：使用logging模块记录脚本执行过程
4. **验证设计**：在运行仿真前验证设计
5. **参数化**：使用配置字典来管理仿真参数
6. **模块化**：将不同功能分解为独立的函数

## 10. 常见问题和解决方案

1. **项目锁定错误**：在初始化时删除锁文件
2. **验证失败**：检查几何体是否正确创建，避免重叠
3. **端口设置错误**：确保端口连接到正确的面
4. **内存不足**：优化网格设置或使用更少的频率点

通过以上指南，您可以使用PyAEDT创建和控制HFSS仿真。记住要根据具体需求调整参数和设置。
