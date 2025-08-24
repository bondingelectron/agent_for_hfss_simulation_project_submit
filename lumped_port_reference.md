# PyAEDT 集总端口创建方法参考

## 主要方法

### 1. 基本 lumped_port() 方法

```python
# 基本语法
hfss.lumped_port(
    assignment,              # 主对象（信号线名称、ID、Object3D对象或FacePrimitive）
    reference=None,          # 参考对象（地平面名称或对象）
    create_port_sheet=False, # 是否创建端口面
    port_on_plane=True,      # 是否在正交平面上创建端口
    integration_line=0,      # 积分线方向或两点坐标
    impedance=50,            # 端口阻抗
    name=None,               # 端口名称
    renormalize=True,        # 是否重新归一化
    deembed=False,           # 去嵌入距离（毫米）
    terminals_rename=True    # 是否重命名终端
)
```

### 2. 常用示例

**微带线端口示例：**
```python
# 定义积分线（从信号线到地平面）
port1_integration_line = [["0mm", "0mm", "0mm"], ["0mm", "0mm", "-t_sub - t_line"]]

hfss.lumped_port(
    name="Port1",
    start_object="microstrip_line",  # 信号线名称
    reference_object="ground_plane", # 地平面名称  
    impedance=50,
    create_port_sheet=True,
    port_on_plane=True,
    integration_line=port1_integration_line,
    axisdir=hfss.AxisDir.YNeg
)
```

**天线馈电端口示例：**
```python
port = hfss.lumped_port(
    assignment=antenna.faces[0],  # 天线表面
    reference=ground,             # 地平面对象
    impedance=50,
    name="AntennaFeed"
)
```

### 3. 积分线方向选项

```python
# 使用预定义方向
hfss.AxisDir.XNeg  # X负方向
hfss.AxisDir.YNeg  # Y负方向  
hfss.AxisDir.ZNeg  # Z负方向
hfss.AxisDir.XPos  # X正方向
hfss.AxisDir.YPos  # Y正方向
hfss.AxisDir.ZPos  # Z正方向

# 或使用两点坐标
integration_line = [["x1", "y1", "z1"], ["x2", "y2", "z2"]]
```

### 4. 其他相关方法

**螺旋集总端口：**
```python
hfss.create_spiral_lumped_port(
    assignment,    # 第一个对象
    reference,     # 第二个对象  
    width=None,    # 端口宽度
    name=None      # 端口名称
)
```

**Stackup3D中的端口创建：**
```python
# 用于堆叠结构
my_patch.create_lumped_port(
    reference_layer,  # 参考层（通常是地层）
    opposite_side=False,
    port_name=None,
    axisdir=None
)
```

## 最佳实践

1. **对象引用**：使用对象名称字符串或对象实例
2. **阻抗匹配**：根据系统特性设置正确的阻抗值
3. **端口命名**：使用有意义的名称便于后续分析
4. **积分线方向**：确保与电场方向一致
5. **错误处理**：添加适当的异常处理

## 典型应用场景

- 微带线、带状线电路
- 天线馈电网络  
- 集总元件建模
- 微波电路端口连接

记住这些方法，在编写HFSS自动化脚本时可以快速创建正确的集总端口。
