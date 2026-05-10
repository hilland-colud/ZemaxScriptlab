import win32com.client
import pythoncom
import time

def init_com():
    try:
        pythoncom.CoInitialize()
    except:
        pass

def connect_to_zemax():
    init_com()
    try:
        connection = win32com.client.Dispatch("ZOSAPI.ZOSAPI_Connection")
        app = connection.ConnectAsExtension(0)
        system = app.PrimarySystem
        if system:
            print("✅ 连接成功")
            return {'connection': connection, 'app': app, 'system': system}
    except Exception as e:
        print(f"❌ 连接失败: {e}")
    return None

if __name__ == "__main__":
    print("🚀 正在连接Zemax...")
    result = connect_to_zemax()
    if result:
        print(f"系统对象: {result['system']}")
        print("\n🔄 保持连接中... (按Ctrl+C退出)")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 已退出")