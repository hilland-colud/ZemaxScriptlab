import os
import re
import sys
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.config import get_save_path, DATA_DIR


def run_diffraction_energy_analysis(zemax_objects):
    """
    衍射能量分析
    """
    if not zemax_objects:
        print("❌ 未提供 Zemax 连接对象")
        return None
    
    system = zemax_objects['system']
    
    try:
        print("📊 运行衍射能量分析...")
        
        diff_energy = system.Analyses.New_DiffractionEncircledEnergy()
        diff_energy.ApplyAndWaitForCompletion()
        results = diff_energy.GetResults()
        
        data_series = results.GetDataSeries(0)
        
        export_path = os.path.join(DATA_DIR, f'diffraction_energy_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt')
        results.GetTextFile(export_path)
        
        with open(export_path, 'r', encoding='utf-16') as f:
            text = f.read()
        
        diff_energy.Close()
        
        print(f"✅ 已保存: {export_path}")
        return data_series
        
    except Exception as e:
        print(f"❌ 失败: {e}")
        return None
