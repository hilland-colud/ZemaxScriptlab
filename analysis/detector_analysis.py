import os
import numpy as np
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.config import get_save_path


def get_detector_data(zemax_objects, detector_number=1):
    """
    读取探测器数据（二维照度分布）
    
    Args:
        zemax_objects: Zemax 连接对象字典
        detector_number: 探测器编号
    
    Returns:
        dict: 包含数据、坐标范围、像素尺寸的字典
    """
    if not zemax_objects:
        print("❌ 未提供 Zemax 连接对象")
        return None
    
    system = zemax_objects['system']
    
    try:
        print(f"📊 读取探测器 {detector_number} 数据...")
        
        detector = system.Analyses.New_Analysis(36)
        settings = detector.GetSettings()
        
        if hasattr(settings, 'Detector'):
            settings.Detector.SetDetectorNumber(detector_number)
        if hasattr(settings, 'ShowAs'):
            settings.ShowAs = 1
        
        detector.ApplyAndWaitForCompletion()
        results = detector.GetResults()
        
        grid = results.GetDataGrid(0)
        irradiance = np.array(grid.Values)
        
        x_range = (grid.MinX, grid.MinX + grid.Dx * (grid.Nx - 1))
        y_range = (grid.MinY, grid.MinY + grid.Dy * (grid.Ny - 1))
        
        detector.Close()
        
        print(f"✅ 探测器数据读取完成")
        print(f"   数据尺寸: {irradiance.shape}")
        print(f"   X范围: {x_range}")
        print(f"   Y范围: {y_range}")
        
        return {
            'data': irradiance,
            'x_range': x_range,
            'y_range': y_range,
            'pixel_size': (grid.Dx, grid.Dy)
        }
        
    except Exception as e:
        print(f"❌ 探测器数据读取失败: {e}")
        return None


def plot_detector_irradiance(detector_data, save_path=None):
    """
    绘制探测器照度分布图
    
    Args:
        detector_data: get_detector_data 返回的数据
        save_path: 可选，保存路径
    """
    if not detector_data:
        print("❌ 无数据可绘图")
        return
    
    try:
        import matplotlib.pyplot as plt
        
        data = detector_data['data']
        x_range = detector_data['x_range']
        y_range = detector_data['y_range']
        
        plt.figure(figsize=(10, 8))
        plt.imshow(data, extent=[x_range[0], x_range[1], y_range[0], y_range[1]],
                   cmap='hot', origin='lower', aspect='auto')
        plt.colorbar(label='Irradiance')
        plt.xlabel('X (mm)')
        plt.ylabel('Y (mm)')
        plt.title('Detector Irradiance Distribution')
        
        if save_path:
            plt.savefig(save_path)
            print(f"✅ 图像已保存: {save_path}")
        else:
            plt.show()
        
        plt.close()
        
    except Exception as e:
        print(f"❌ 绘图失败: {e}")


def run_detector_analysis(zemax_objects, detector_number=1, save_path=None):
    """
    运行完整的探测器分析
    
    Args:
        zemax_objects: Zemax 连接对象字典
        detector_number: 探测器编号
        save_path: 可选，图像保存路径
    """
    detector_data = get_detector_data(zemax_objects, detector_number)
    
    if detector_data:
        plot_detector_irradiance(detector_data, save_path)
    
    return detector_data
