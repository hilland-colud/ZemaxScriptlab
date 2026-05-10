import os
import re
from datetime import datetime
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.config import DATA_DIR


def run_field_curvature_distortion(zemax_objects, save_dir=None):
    """
    运行场曲/畸变分析并导出数据
    """
    if not zemax_objects:
        print("❌ 未提供 Zemax 连接对象")
        return None
    
    system = zemax_objects['system']
    
    try:
        print("📊 运行场曲/畸变分析...")
        
        fc = system.Analyses.New_FieldCurvatureAndDistortion()
        fc.ApplyAndWaitForCompletion()
        
        if save_dir is None:
            save_dir = DATA_DIR
        os.makedirs(save_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        txt_path = os.path.join(save_dir, f'field_curvature_{timestamp}.txt')
        try:
            fc.GetTextFile(txt_path)
            print(f"✅ 数据已保存: {txt_path}")
        except:
            results = fc.GetResults()
            results.GetTextFile(txt_path)
            print(f"✅ 数据已保存 (通过 results): {txt_path}")
        
        with open(txt_path, 'r', encoding='utf-16') as f:
            text = f.read()
        
        fc_x = []
        fc_sag = []
        fc_tan = []
        dist_x = []
        dist_y = []
        
        lines = text.split('\n')
        
        in_fc = False
        for line in lines:
            if '场曲' in line or 'Field Curvature' in line:
                in_fc = True
                continue
            if '畸变' in line or 'Distortion' in line:
                in_fc = False
                continue
            
            if in_fc:
                numbers = re.findall(r'[\d.]+', line)
                if len(numbers) >= 3:
                    try:
                        fc_x.append(float(numbers[0]))
                        fc_sag.append(float(numbers[1]))
                        fc_tan.append(float(numbers[2]))
                    except:
                        pass
        
        in_dist = False
        for line in lines:
            if '畸变' in line or 'Distortion' in line:
                in_dist = True
                continue
            if in_dist:
                numbers = re.findall(r'[\d.]+', line)
                if len(numbers) >= 2:
                    try:
                        dist_x.append(float(numbers[0]))
                        dist_y.append(float(numbers[1]))
                    except:
                        pass
                elif line.strip() == '' and dist_x:
                    break
        
        fc.Close()
        
        result = {
            'field_curvature': {'x': fc_x, 'sagittal': fc_sag, 'tangential': fc_tan} if fc_x else None,
            'distortion': {'x': dist_x, 'y': dist_y} if dist_x else None,
            'save_path': txt_path
        }
        
        print("\n" + "=" * 70)
        print("📊 场曲/畸变数据 (printf 格式)")
        print("=" * 70)
        
        if fc_x:
            print(f"# 场曲数据点数: {len(fc_x)}")
            print("-" * 60)
            print(f"{'Field':<10} {'Sagittal':<15} {'Tangential':<15} {'Distortion':<15}")
            print("-" * 60)
            for i in range(len(fc_x)):
                d_val = dist_y[i] if i < len(dist_y) else 0
                print(f"{fc_x[i]:<10.4f} {fc_sag[i]:<15.4f} {fc_tan[i]:<15.4f} {d_val:<15.4f}")
            print("=" * 70)
        else:
            print("⚠️ 未找到场曲数据")
        
        if dist_x and not fc_x:
            print(f"# 畸变数据点数: {len(dist_x)}")
            print("-" * 40)
            print(f"{'Field':<15} {'Distortion (%)':<15}")
            print("-" * 40)
            for i in range(len(dist_x)):
                print(f"{dist_x[i]:<15.4f} {dist_y[i]:<15.4f}")
            print("=" * 70)
        
        return result
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return None


def run_field_curvature_analysis(zemax_objects):
    return run_field_curvature_distortion(zemax_objects)