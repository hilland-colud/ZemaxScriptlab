import os
import sys
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.config import get_save_path, DATA_DIR


def run_huygens_mtf(zemax_objects, save_dir=None):
    """
    运行惠更斯MTF分析并导出数据
    """
    if not zemax_objects:
        print("❌ 未提供 Zemax 连接对象")
        return None
    
    system = zemax_objects['system']
    
    try:
        print("📊 运行惠更斯MTF分析...")
        
        hmtf = system.Analyses.New_HuygensMtf()
        hmtf.ApplyAndWaitForCompletion()
        results = hmtf.GetResults()
        
        if save_dir is None:
            save_dir = DATA_DIR
        os.makedirs(save_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        mtf_data = []
        
        for seriesNum in range(results.NumberOfDataSeries):
            data = results.GetDataSeries(seriesNum)
            x = list(data.XData.Data)
            y = list(data.YData.Data)
            mtf_data.append({
                'description': data.Description,
                'frequency': x,
                'mtf': y
            })
        
        if mtf_data:
            mtf_path = os.path.join(save_dir, f'huygens_mtf_{timestamp}.txt')
            with open(mtf_path, 'w', encoding='utf-8') as f:
                f.write("# Huygens MTF Data\n")
                f.write(f"# Generated: {datetime.now()}\n")
                f.write("# Frequency(lp/mm)\tSagittal\tTangential\n")
                for i in range(len(mtf_data[0]['frequency'])):
                    f.write(f"{mtf_data[0]['frequency'][i]}\t")
                    if len(mtf_data) > 1:
                        f.write(f"{mtf_data[0]['mtf'][i]}\t{mtf_data[1]['mtf'][i]}\n")
                    else:
                        f.write(f"{mtf_data[0]['mtf'][i]}\t{mtf_data[0]['mtf'][i]}\n")
            print(f"✅ MTF数据已保存: {mtf_path}")
        
        hmtf.Close()
        
        print("\n" + "=" * 70)
        print("📊 Huygens MTF 数据 (printf 格式)")
        print("=" * 70)
        if mtf_data:
            print(f"# 频率范围: {min(mtf_data[0]['frequency']):.4f} - {max(mtf_data[0]['frequency']):.4f} lp/mm")
            print(f"# 数据点数: {len(mtf_data[0]['frequency'])}")
            print("-" * 70)
            print(f"{'Freq(lp/mm)':<15} {'Sagittal':<15} {'Tangential':<15}")
            print("-" * 70)
            for i in range(len(mtf_data[0]['frequency'])):
                freq = mtf_data[0]['frequency'][i]
                sag = mtf_data[0]['mtf'][i] if len(mtf_data) > 0 else 0
                tan = mtf_data[1]['mtf'][i] if len(mtf_data) > 1 else sag
                print(f"{freq:<15.4f} {sag:<15.4f} {tan:<15.4f}")
            print("=" * 70)
        
        return mtf_data
        
    except Exception as e:
        print(f"❌ 惠更斯MTF分析失败: {e}")
        return None


def run_huygens_mtf_analysis(zemax_objects):
    return run_huygens_mtf(zemax_objects)