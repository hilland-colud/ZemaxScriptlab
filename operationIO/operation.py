import os
import csv
from datetime import datetime

WORK_DIR = r"d:\VSCODE\zemaxs\data"

if not os.path.exists(WORK_DIR):
    os.makedirs(WORK_DIR)


def insert_delete_surface(zemax_objects, mode="insert", row_num=1):
    """
    插入 or 删除透镜面
    :param zemax_objects: Zemax连接对象
    :param mode: "insert" 插入 / "delete" 删除
    :param row_num: 操作的行号（从1开始）
    """
    system = zemax_objects['system']
    lde = system.LDEinsert
    
    if mode == "insert":
        lde.InsertNewSurfaceAt(row_num)
        print(f"✅ 在第{row_num}行前插入了新表面")
        
    elif mode == "delete":
        lde.DeleteSurfaceAt(row_num)
        print(f"✅ 删除了第{row_num}行表面")


def set_surface_parameter(zemax_objects, row_num, param_type, value):
    """
    修改指定面的参数
    :param row_num: 面号（从1开始）
    :param param_type: 参数类型 "radius"/"thickness"/"glass"/"conic"
    :param value: 要设置的值
    """
    system = zemax_objects['system']
    lde = system.LDE
    surface = lde.GetSurfaceAt(row_num)

    if param_type == "radius":
        surface.Radius = value
        print(f"✅ 设置面{row_num}曲率半径 = {value}")
    elif param_type == "thickness":
        surface.Thickness = value
        print(f"✅ 设置面{row_num}厚度 = {value}")
    elif param_type == "glass":
        surface.Material = value
        print(f"✅ 设置面{row_num}玻璃 = {value}")
    elif param_type == "conic":
        surface.Conic = value
        print(f"✅ 设置面{row_num}圆锥系数 = {value}")


def get_surface_parameter(zemax_objects, row_num, param_type):
    """读取表面参数"""
    system = zemax_objects['system']
    lde = system.LDE
    try:
        surface = lde.GetSurfaceAt(row_num)
        if param_type == "radius":
            return surface.Radius
        elif param_type == "thickness":
            return surface.Thickness
        elif param_type == "glass":
            return surface.Material
        elif param_type == "conic":
            return surface.Conic
        else:
            print(f"❌ 未知参数: {param_type}，可用: radius/thickness/glass/conic")
            return None
    except Exception as e:
        print(f"❌ 读取失败: {e}")
        return None


def get_lens_data(zemax_objects):
    """读取镜头数据"""
    system = zemax_objects['system']
    try:
        lde = system.LDE
        num_surfaces = lde.NumberOfSurfaces
        surfaces = []
        for i in range(num_surfaces):
            surf = lde.GetSurfaceAt(i)
            surfaces.append({
                'index': i,
                'radius': surf.Radius if hasattr(surf, 'Radius') else 0,
                'thickness': surf.Thickness if hasattr(surf, 'Thickness') else 0,
                'material': surf.Material if hasattr(surf, 'Material') else '',
            })
        return {'num_surfaces': num_surfaces, 'surfaces': surfaces}
    except Exception as e:
        print(f"❌ 读取失败: {e}")
        return None


def export_lens_to_csv(zemax_objects, csv_path=None):
    """导出镜头数据到CSV"""
    system = zemax_objects['system']
    if csv_path is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        csv_path = os.path.join(WORK_DIR, f"lens_{timestamp}.csv")
    try:
        data = get_lens_data(zemax_objects)
        if data is None:
            return None
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Index', 'Radius', 'Thickness', 'Material'])
            for s in data['surfaces']:
                writer.writerow([s['index'], s['radius'], s['thickness'], s['material']])
        print(f"✅ 已导出: {csv_path}")
        return csv_path
    except Exception as e:
        print(f"❌ 导出失败: {e}")
        return None


def add_field(zemax_objects, x, y, weight=1.0):
    """添加视场"""
    system = zemax_objects['system']
    try:
        fields = system.SystemData.Fields
        new_field = fields.AddField(x, y, weight)
        print(f"✅ 添加视场: x={x}, y={y}, weight={weight}")
        return new_field
    except Exception as e:
        print(f"❌ 添加视场失败: {e}")
        return None


def get_field_data(zemax_objects):
    """获取所有视场数据"""
    system = zemax_objects['system']
    try:
        fields = system.SystemData.Fields
        num_fields = fields.NumberOfFields
        field_list = []
        for i in range(num_fields):
            f = fields.GetField(i + 1)
            field_list.append({
                'index': i + 1,
                'x': float(f.X),
                'y': float(f.Y),
                'weight': float(f.Weight)
            })
        return {'num_fields': num_fields, 'fields': field_list}
    except Exception as e:
        print(f"❌ 获取视场失败: {e}")
        return None


def set_field_type(zemax_objects, field_type="ParaxialImageHeight"):
    """设置视场类型"""
    system = zemax_objects['system']
    try:
        fields = system.SystemData.Fields
        field_types = {
            "ParaxialImageHeight": system.ZOSAPI.SystemData.FieldType.ParaxialImageHeight,
            "ObjectHeight": system.ZOSAPI.SystemData.FieldType.ObjectHeight,
            "RealImageHeight": system.ZOSAPI.SystemData.FieldType.RealImageHeight,
        }
        if field_type in field_types:
            fields.SetFieldType(field_types[field_type])
            print(f"✅ 视场类型已设置为: {field_type}")
        else:
            print(f"❌ 未知类型: {field_type}")
    except Exception as e:
        print(f"❌ 设置视场类型失败: {e}")