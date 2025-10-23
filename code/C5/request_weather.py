import csv
import requests
import os

# ==============================
# 1. 从 CSV 加载城市名到 Location_ID 的映射
# ==============================
def load_city_mapping(csv_file="China-City-List-latest.csv"):
    """加载 CSV 文件，返回 {中文城市名: Location_ID} 字典"""
    city_map = {}
    try:
        with open(csv_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = row.get("Location_Name_ZH")
                loc_id = row.get("Location_ID")
                if name and loc_id:
                    city_map[name] = loc_id
    except Exception as e:
        print(f"❌ 加载城市列表失败: {e}")
        return {}
    return city_map

# 全局加载一次（避免重复读文件）
CITY_MAP = load_city_mapping()

# ==============================
# 2. 根据城市名获取天气（整合版）
# ==============================
def get_weather_by_city_name(city_name, api_key="e53a52da71ef475baff074afa347183f"):
    if api_key is None:
        api_key = os.getenv("QWEATHER_PRIVATE_KEY")
        if not api_key:
            print("❌ 请设置 QWEATHER_PRIVATE_KEY")
            return None

    # 查找 Location ID（支持 "北京" 和 "北京市"）
    location_id = CITY_MAP.get(city_name) or CITY_MAP.get(city_name + "市")
    if not location_id:
        print(f"❌ 未在城市列表中找到: {city_name}")
        return None

    # 构造 URL（直接拼接）
    url = f"https://n62vhen3hm.re.qweatherapi.com/v7/weather/now?location={location_id}"
    headers = {"X-QW-Api-Key": api_key}

    try:
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code != 200:
            print(f"❌ HTTP 错误: {resp.status_code}")
            return None

        data = resp.json()
        if data.get("code") != "200":
            print(f"❌ API 错误: {data.get('message', '未知')}")
            return None

        # ✅ 关键修改：不再依赖 data["location"]
        now = data["now"]
        return {
            "city": city_name,            # 使用用户输入的城市名
            "location_id": location_id,
            "temp": now["temp"],
            "feels_like": now["feelsLike"],
            "text": now["text"],
            "wind_dir": now["windDir"],
            "humidity": now["humidity"],
            "update_time": data["updateTime"]
        }

    except Exception as e:
        print(f"❌ 异常: {e}")
        return None

# ==============================
# 3. 使用示例
# ==============================
if __name__ == "__main__":
    # 方式 1：通过环境变量（推荐）
    # export QWEATHER_PRIVATE_KEY="e53a52da71ef475baff074afa347183f"
    
    # 方式 2：临时传入（不推荐用于生产）
    API_KEY = "e53a52da71ef475baff074afa347183f"  # ← 仅用于测试！

    city = "北京"
    weather = get_weather_by_city_name(city, api_key=API_KEY)

    if weather:
        print(f"\n🌤️  {weather['city']} 当前天气")
        print(f"🌡️  温度: {weather['temp']}°C (体感 {weather['feels_like']}°C)")
        print(f"☁️  天气: {weather['text']}")
        print(f"💨 风向: {weather['wind_dir']}")
        print(f"💧 湿度: {weather['humidity']}%")
        print(f"🕒 更新时间: {weather['update_time']}")
    else:
        print("未能获取天气信息")