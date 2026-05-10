import os
import sys
import numpy as np
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.config import get_save_path, DATA_DIR


def run_huygens_psf(zemax_objects, save_dir=None):
    """
    运行惠更斯PSF分析并导出二维强度数据
    """
    if not zemax_objects:
        print("❌ 未提供 Zemax 连接对象")
        return None
    
    system = zemax_objects['system']
    
    try:
        print("📊 运行惠更斯PSF分析...")
        
        psf = system.Analyses.New_HuygensPsf()
        psf.ApplyAndWaitForCompletion()
        results = psf.GetResults()
        
        if results.NumberOfDataGrids > 0:
            grid = results.GetDataGrid(0)
            intensity = np.array(grid.Values)
            
            print(f"✅ PSF数据尺寸: {intensity.shape}")
            
            if save_dir is None:
                save_dir = DATA_DIR
            os.makedirs(save_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            data_path = os.path.join(save_dir, f'huygens_psf_{timestamp}.txt')
            with open(data_path, 'w', encoding='utf-8') as f:
                f.write("# Huygens PSF Data\n")
                f.write(f"# Generated: {datetime.now()}\n")
                f.write(f"# Grid Size: {intensity.shape[0]} x {intensity.shape[1]}\n")
                np.savetxt(f, intensity, fmt='%.6e', delimiter='\t')
            print(f"✅ PSF数据已保存: {data_path}")
            
            try:
                import matplotlib.pyplot as plt
                img_path = os.path.join(save_dir, f'huygens_psf_{timestamp}.png')
                plt.figure(figsize=(8, 6))
                plt.imshow(intensity, cmap='hot', origin='lower')
                plt.colorbar(label='Intensity')
                plt.title('Huygens PSF')
                plt.savefig(img_path, dpi=150, bbox_inches='tight')
                plt.close()
                print(f"✅ PSF图像已保存: {img_path}")
            except:
                pass
            
            psf.Close()
            
            print("\n" + "=" * 70)
            print("📊 Huygens PSF 数据 (printf 格式)")
            print("=" * 70)
            print(f"# 网格尺寸: {intensity.shape[0]} x {intensity.shape[1]}")
            print(f"# 峰值强度: {np.max(intensity):.6e}")
            print(f"# 中心强度: {intensity[intensity.shape[0]//2, intensity.shape[1]//2]:.6e}")
            print("-" * 70)
            print("# 中心行数据 (归一化):")
            center_row = intensity[intensity.shape[0]//2] / np.max(intensity)
            for i in range(0, len(center_row), max(1, len(center_row)//20)):
                print(f"  [{i:3d}] = {center_row[i]:.4f}")
            print("=" * 70)
            
            return {
                'intensity': intensity,
                'shape': intensity.shape,
                'save_path': data_path
            }
        else:
            print("❌ 未找到PSF数据网格")
            psf.Close()
            return None
            
    except Exception as e:
        print(f"❌ 惠更斯PSF分析失败: {e}")
        return None


def run_huygens_psf_analysis(zemax_objects):
    return run_huygens_psf(zemax_objects)