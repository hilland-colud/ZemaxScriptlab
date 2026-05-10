import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bascic.connet import connect_to_zemax
from analysis.mtf_generator import generate_mtf_data_api, get_mtf_summary, print_mtf_data
from analysis.geometric_image import run_geometric_image_analysis
from analysis.spot_analysis import run_spot_analysis
from analysis.detector_analysis import run_detector_analysis
from analysis.energy_analysis import run_energy_analysis
from analysis.FieldCurvatureAndDistortion import run_field_curvature_distortion
from analysis.HuygensPsf import run_huygens_psf
from analysis.HuygensMtf import run_huygens_mtf
from analysis.DiffractionEncircledEnergy import run_diffraction_energy_analysis


def print_help():
    print("""
📋 可用命令:
    mtf       - MTF 分析
    plot-mtf  - MTF 绘图
    geo       - Geometric Image 分析
    spot      - Spot Diagram 分析
    detector  - Detector 分析
    ee        - Geometric Encircled Energy 分析
    fc        - Field Curvature / Distortion 分析
    psf       - Huygens PSF 分析
    hmtf      - Huygens MTF 分析
    de        - Diffraction Energy 分析
    all       - 运行所有分析
    help      - 显示帮助
    quit      - 退出程序
""")


def main():
    print("🚀 正在连接Zemax...")
    zemax_objects = connect_to_zemax()
    
    if not zemax_objects:
        print("❌ 连接失败，程序退出")
        return
    
    print("\n✅ 连接成功！")
    try:
        print(f"系统名称: {zemax_objects['system'].SystemName}")
        print(f"文件路径: {zemax_objects['system'].LastFile}")
    except:
        print("系统信息获取失败")
    
    print_help()
    
    while True:
        try:
            cmd = input("\n> ").strip().lower()
            
            if cmd == "help" or cmd == "?":
                print_help()
                
            elif cmd == "mtf":
                print("\n📊 运行 MTF 分析...")
                print_mtf_data(zemax_objects)
                
            elif cmd == "plot-mtf":
                print("\n📊 运行 MTF 绘图...")
                export_mtf_image(zemax_objects)
                
            elif cmd == "mtf-plot":
                print("\n📊 运行 MTF 分析并绘图...")
                mtf_data = generate_mtf_data_api(zemax_objects)
                if mtf_data:
                    summary = get_mtf_summary(mtf_data)
                    print(f"  视场数量: {summary['num_fields']}")
                    for field in summary['fields']:
                        print(f"  视场 {field['series']+1}: 平均MTF={field['avg_mtf']:.3f}")
                
            elif cmd == "geo":
                print("\n📊 运行 Geometric Image 分析...")
                run_geometric_image_analysis(zemax_objects)
                
            elif cmd == "spot":
                print("\n📊 运行 Spot Diagram 分析...")
                rms_vals, geo_vals = run_spot_analysis(zemax_objects)
                if rms_vals:
                    print(f"  RMS: {rms_vals}")
                    print(f"  GEO: {geo_vals}")
                
            elif cmd == "detector":
                print("\n📊 运行 Detector 分析...")
                run_detector_analysis(zemax_objects)
                
            elif cmd == "ee":
                print("\n📊 运行 Geometric Encircled Energy 分析...")
                run_energy_analysis(zemax_objects)
                
            elif cmd == "fc":
                print("\n📊 运行 Field Curvature / Distortion 分析...")
                fc_result = run_field_curvature_distortion(zemax_objects)
                if fc_result:
                    print(f"  ✅ 场曲数据点数: {len(fc_result['field_curvature']['x'])}")
                    print(f"  ✅ 畸变数据点数: {len(fc_result['distortion']['x'])}")
                
            elif cmd == "psf":
                print("\n📊 运行 Huygens PSF 分析...")
                psf_result = run_huygens_psf(zemax_objects)
                if psf_result:
                    print(f"  ✅ PSF尺寸: {psf_result['shape']}")
                
            elif cmd == "hmtf":
                print("\n📊 运行 Huygens MTF 分析...")
                mtf_result = run_huygens_mtf(zemax_objects)
                if mtf_result:
                    print(f"  ✅ MTF数据系列: {len(mtf_result)}")
                
            elif cmd == "de":
                print("\n📊 运行 Diffraction Energy 分析...")
                run_diffraction_energy_analysis(zemax_objects)
                
            elif cmd == "all":
                print("\n📊 运行所有分析...")
                print("\n📊 运行 MTF 分析...")
                mtf_data = generate_mtf_data_api(zemax_objects)
                if mtf_data:
                    summary = get_mtf_summary(mtf_data)
                    print(f"  视场数量: {summary['num_fields']}")
                
                print("\n📊 运行 Geometric Image 分析...")
                run_geometric_image_analysis(zemax_objects)
                
                print("\n📊 运行 Spot Diagram 分析...")
                rms_vals, geo_vals = run_spot_analysis(zemax_objects)
                if rms_vals:
                    print(f"  RMS: {rms_vals}")
                    print(f"  GEO: {geo_vals}")
                
                print("\n📊 运行 Detector 分析...")
                run_detector_analysis(zemax_objects)
                
                print("\n📊 运行 Geometric Encircled Energy 分析...")
                run_energy_analysis(zemax_objects)
                
                print("\n📊 运行 Field Curvature / Distortion 分析...")
                run_field_curvature_distortion(zemax_objects)
                
                print("\n📊 运行 Huygens PSF 分析...")
                run_huygens_psf(zemax_objects)
                
                print("\n📊 运行 Huygens MTF 分析...")
                run_huygens_mtf(zemax_objects)
                
                print("\n📊 运行 Diffraction Energy 分析...")
                run_diffraction_energy_analysis(zemax_objects)
                
                analyses = zemax_objects['system'].Analyses
                count = analyses.NumberOfAnalyses
                print(f"\n🔒 正在关闭 {count} 个分析窗口...")
                for i in range(count - 1, -1, -1):
                    try:
                        analyses.CloseAnalysis(i)
                    except:
                        pass
                print("✅ 所有分析已完成")
                
            elif cmd == "quit" or cmd == "exit" or cmd == "q":
                print("\n👋 退出程序")
                break
                
            elif cmd == "":
                continue
                
            else:
                print(f"❓ 未知命令: {cmd}")
                
        except KeyboardInterrupt:
            print("\n👋 用户中断")
            break
        except Exception as e:
            print(f"❌ 错误: {e}")


if __name__ == "__main__":
    main()