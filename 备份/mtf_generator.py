import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime


def generate_mtf_data_api(zemax_objects, save_path=None):
    """
    使用 Zemax API 读取 MTF 数据并导出到 txt 文件
    """
    if not zemax_objects:
        print("❌ 未提供 Zemax 连接对象")
        return None
    
    if not save_path:
        save_path = r"d:\VSCODE\zemaxProject\data\mtf_export.txt"
    
    system = zemax_objects['system']
    
    try:
        print("📊 使用 Zemax API 读取 MTF 数据...")
        
        mtf = system.Analyses.New_Analysis(17)
        mtf.ApplyAndWaitForCompletion()
        results = mtf.GetResults()
        
        with open(save_path, 'w', encoding='utf-8') as f:
            f.write("# MTF Data Export\n")
            f.write(f"# Generated: {datetime.now()}\n")
            f.write("# Frequency(lp/mm)\tSagittal\tTangential\n")
            
            for seriesNum in range(results.NumberOfDataSeries):
                data = results.GetDataSeries(seriesNum)
                
                x_data = data.XData.Data
                y_data = data.YData.Data
                
                x_list = list(x_data)
                y_array = np.array(y_data)
                
                if y_array.ndim == 2:
                    for i in range(len(x_list)):
                        f.write(f"{x_list[i]}\t{y_array[i, 0]}\t{y_array[i, 1]}\n")
                else:
                    for i in range(len(x_list)):
                        f.write(f"{x_list[i]}\t{y_array[i]}\t{y_array[i]}\n")
        
        print(f"✅ MTF数据已导出到: {save_path}")
        
        return read_mtf_from_txt(save_path)
        
    except Exception as e:
        print(f"❌ MTF 分析失败: {e}")
        return None


def read_mtf_from_txt(file_path):
    """
    从导出的 MTF txt 文件读取数据
    """
    freqs = []
    sagittal = []
    tangential = []
    
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            parts = line.split('\t')
            if len(parts) >= 3:
                try:
                    freqs.append(float(parts[0]))
                    sagittal.append(float(parts[1]))
                    tangential.append(float(parts[2]))
                except:
                    continue
    
    if not freqs:
        return None
    
    plt.figure(figsize=(10, 6))
    plt.plot(freqs, sagittal, 'b-o', label='Sagittal (弧矢)', linewidth=2)
    plt.plot(freqs, tangential, 'r--s', label='Tangential (子午)', linewidth=2)
    plt.xlabel('Frequency (lp/mm)')
    plt.ylabel('MTF')
    plt.title('Modulation Transfer Function')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.show()
    
    return [{
        'series': 0,
        'frequency': freqs,
        'sagittal': sagittal,
        'tangential': tangential
    }]


def get_mtf_summary(mtf_data):
    """
    获取 MTF 数据摘要
    
    Args:
        mtf_data: generate_mtf_data 返回的数据
    
    Returns:
        包含关键 MTF 指标的字典
    """
    if not mtf_data:
        return None
    
    summary = {
        'num_fields': len(mtf_data),
        'fields': []
    }
    
    for field_data in mtf_data:
        freq = field_data['frequency']
        sag = field_data['sagittal']
        tan = field_data['tangential']
        
        avg_mtf = np.mean(sag + tan)
        max_mtf = max(sag + tan)
        
        cutoff_sag = None
        cutoff_tan = None
        
        for i, val in enumerate(sag):
            if val <= 0.5:
                cutoff_sag = freq[i]
                break
        
        for i, val in enumerate(tan):
            if val <= 0.5:
                cutoff_tan = freq[i]
                break
        
        summary['fields'].append({
            'series': field_data['series'],
            'avg_mtf': avg_mtf,
            'max_mtf': max_mtf,
            'cutoff_sagittal': cutoff_sag,
            'cutoff_tangential': cutoff_tan
        })
    
    return summary