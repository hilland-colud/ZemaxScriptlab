import os
import re
import sys
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def get_encircled_energy_all_fields(zemax_objects, save_dir=None):
    """
    获取所有视场的圈入能量数据并保存
    """
    if not zemax_objects:
        print("❌ 未提供 Zemax 连接对象")
        return None
    
    system = zemax_objects['system']
    
    try:
        num_fields = system.SystemData.Fields.NumberOfFields
        print(f"📊 找到 {num_fields} 个视场")
        
        if save_dir is None:
            save_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        os.makedirs(save_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        all_data = {}
        
        for field_num in range(1, num_fields + 1):
            print(f"\n📊 处理视场 {field_num}...")
            
            analysis = system.Analyses.New_GeometricEncircledEnergy()
            settings = analysis.GetSettings()
            
            try:
                settings.Field.SelectField(field_num)
            except:
                try:
                    settings.FieldNumber = field_num
                except:
                    pass
            
            analysis.ApplyAndWaitForCompletion()
            results = analysis.GetResults()
            
            save_path = os.path.join(save_dir, f'encircled_energy_field{field_num}_{timestamp}.txt')
            results.GetTextFile(save_path)
            print(f"✅ 已保存: {save_path}")
            
            with open(save_path, 'r', encoding='utf-16') as f:
                text = f.read()
            
            radii = []
            energy = []
            lines = text.split('\n')
            in_table = False
            
            for line in lines:
                if '辐射距离' in line and '分数' in line:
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
            
            field_angle = 0
            try:
                field = system.SystemData.Fields.GetField(field_num)
                field_angle = field.Y
            except:
                pass
            
            all_data[f'Field_{field_num}'] = {
                'field_num': field_num,
                'field_angle': field_angle,
                'radii': radii,
                'energy': energy,
                'save_path': save_path
            }
            print(f"   ✅ 视场 {field_num}: {len(radii)} 个数据点, 角度 {field_angle}°")
            
            analysis.Close()
        
        print("\n" + "=" * 70)
        print("📊 包围能量数据 (printf 格式)")
        print("=" * 70)
        
        for field_name, data in all_data.items():
            print(f"\n{field_name} (角度: {data['field_angle']}°):")
            print("-" * 50)
            print(f"{'Radius':<15} {'Energy (%)':<15}")
            print("-" * 50)
            step = max(1, len(data['radii']) // 10)
            for i in range(0, len(data['radii']), step):
                print(f"{data['radii'][i]:<15.4f} {data['energy'][i]:<15.4f}")
            if data['radii']:
                print(f"{data['radii'][-1]:<15.4f} {data['energy'][-1]:<15.4f}")
            print("-" * 50)
            
            for target in [50, 80, 90, 95]:
                for i, e in enumerate(data['energy']):
                    if e >= target:
                        print(f"   💡 {target}% 能量对应半径: {data['radii'][i]:.4f}")
                        break
        
        print("\n" + "=" * 70)
        print("📊 包围能量摘要")
        print("=" * 70)
        print(f"{'视场':<10} {'角度':<10} {'80%半径':<15} {'90%半径':<15} {'95%半径':<15}")
        print("-" * 70)
        for field_name, data in all_data.items():
            r80 = r90 = r95 = "N/A"
            for i, e in enumerate(data['energy']):
                if e >= 80 and r80 == "N/A":
                    r80 = f"{data['radii'][i]:.4f}"
                if e >= 90 and r90 == "N/A":
                    r90 = f"{data['radii'][i]:.4f}"
                if e >= 95 and r95 == "N/A":
                    r95 = f"{data['radii'][i]:.4f}"
            print(f"{field_name:<10} {data['field_angle']:<10.2f} {r80:<15} {r90:<15} {r95:<15}")
        print("=" * 70)
        
        plot_energy_curves(all_data, save_dir, timestamp)
        
        return all_data
        
    except Exception as e:
        print(f"❌ 失败: {e}")
        return None


def plot_energy_curves(all_data, save_dir, timestamp):
    """绘制所有视场的圈入能量曲线"""
    try:
        import matplotlib.pyplot as plt
        
        if not all_data:
            return
        
        plt.figure(figsize=(12, 8))
        
        colors = ['b', 'g', 'r', 'c', 'm', 'y', 'k', 'orange', 'purple', 'brown']
        
        for i, (field_name, data) in enumerate(all_data.items()):
            color = colors[i % len(colors)]
            label = f"{field_name} ({data['field_angle']}°)"
            plt.plot(data['radii'], data['energy'],
                    color=color, linewidth=2,
                    label=label, marker='.', markersize=3)
        
        plt.xlabel('Radius (µm)', fontsize=12)
        plt.ylabel('Encircled Energy (%)', fontsize=12)
        plt.title('Geometric Encircled Energy - All Fields', fontsize=14)
        plt.grid(True, alpha=0.3)
        plt.legend(loc='lower right', fontsize=10)
        plt.xlim(0, max([max(data['radii']) for data in all_data.values()]) * 1.05)
        plt.ylim(0, 105)
        
        plt.axhline(y=80, color='gray', linestyle='--', alpha=0.5)
        plt.axhline(y=90, color='gray', linestyle='--', alpha=0.5)
        
        save_path = os.path.join(save_dir, f'encircled_energy_all_fields_{timestamp}.png')
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"\n✅ 图像已保存: {save_path}")
        
        plt.show()
        
    except Exception as e:
        print(f"❌ 绘图失败: {e}")


def get_energy_summary(all_data):
    """获取圈入能量数据摘要"""
    if not all_data:
        return None
    
    print("\n" + "=" * 60)
    print("📊 圈入能量分析摘要")
    print("=" * 60)
    
    for field_name, data in all_data.items():
        print(f"\n{field_name} ({data['field_angle']}°):")
        
        radii = data['radii']
        energy = data['energy']
        
        def find_radius_for_energy(target_energy):
            for r, e in zip(radii, energy):
                if e >= target_energy:
                    return r
            return radii[-1] if radii else 0
        
        def find_energy_for_radius(target_radius):
            for r, e in zip(radii, energy):
                if r >= target_radius:
                    return e
            return energy[-1] if energy else 0
        
        print(f"  50% 能量半径: {find_radius_for_energy(50):.2f} µm")
        print(f"  80% 能量半径: {find_radius_for_energy(80):.2f} µm")
        print(f"  90% 能量半径: {find_radius_for_energy(90):.2f} µm")
    
    print("\n" + "=" * 60)


def run_energy_analysis(zemax_objects, save_dir=None):
    """运行圈入能量分析"""
    all_data = get_encircled_energy_all_fields(zemax_objects, save_dir)
    if all_data:
        get_energy_summary(all_data)
    return all_data