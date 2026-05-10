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
        
        export_path = os.path.join(DATA_DIR, f'diffraction_energy_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt')
        results.GetTextFile(export_path)
        
        with open(export_path, 'r', encoding='utf-16') as f:
            text = f.read()
        
        diff_energy.Close()
        
        print(f"✅ 已保存: {export_path}")
        
        print("\n" + "=" * 70)
        print("📊 衍射能量数据 (printf 格式)")
        print("=" * 70)
        
        radii, energy = [], []
        in_table = False
        for line in text.split('\n'):
            if '辐射距离' in line or 'fraction' in line.lower():
                in_table = True
                continue
            if in_table:
                if not line.strip() and radii:
                    break
                numbers = re.findall(r'[\d.]+', line)
                if len(numbers) >= 2:
                    try:
                        radii.append(float(numbers[0]))
                        energy.append(float(numbers[1]))
                    except:
                        pass
        
        if radii:
            print(f"# 数据点数: {len(radii)}")
            print("-" * 50)
            print(f"{'Radius':<15} {'Energy (%)':<15}")
            print("-" * 50)
            for i in range(0, len(radii), max(1, len(radii)//15)):
                print(f"{radii[i]:<15.4f} {energy[i]:<15.4f}")
            print("-" * 50)
            print(f"{'...':<15} {'...':<15}")
            print(f"{radii[-1]:<15.4f} {energy[-1]:<15.4f}")
            print("=" * 70)
            print(f"# 最大半径: {max(radii):.4f}, 最大能量: {max(energy):.4f}%")
        
        return {'radii': radii, 'energy': energy, 'export_path': export_path}
        
    except Exception as e:
        print(f"❌ 失败: {e}")
        return None