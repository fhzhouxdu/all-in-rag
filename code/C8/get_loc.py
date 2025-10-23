import requests

def get_current_weather_with_location() -> dict:
    """
    获取基于 IP 定位的当前位置天气信息
    
    Returns:
        dict: 包含 location, weather, temperature, windspeed, winddirection 的字典
              若失败，返回包含 error 字段的字典
    """
    try:
        # Step 1: 通过 IP 获取位置
        ip_info = requests.get("https://ipinfo.io/json", timeout=5).json()
        loc = ip_info.get("loc")
        city = ip_info.get("city", "Unknown")
        
        if not loc or loc == "0,0":
            return {"error": "无法获取有效地理位置"}

        lat, lon = map(float, loc.split(","))
        
        # Step 2: 调用 Open-Meteo 获取天气
        weather_url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "current_weather": True,
            "timezone": "auto"
        }
        weather_resp = requests.get(weather_url, params=params, timeout=5)
        weather_data = weather_resp.json()
        current = weather_data.get("current_weather", {})
        
        if not current:
            return {"error": "天气数据为空"}

        # Step 3: 解析天气代码为中文描述
        weather_code = current.get("weathercode", -1)
        weather_desc_map = {
            0: "晴",
            1: "主要晴",
            2: "部分多云",
            3: "多云",
            45: "雾",
            48: "冻雾",
            51: "小雨",
            53: "中雨",
            55: "大雨",
            56: "冻毛毛雨",
            57: "浓冻毛毛雨",
            61: "小阵雨",
            63: "中阵雨",
            65: "大阵雨",
            66: "冻雨（轻）",
            67: "冻雨（重）",
            71: "小雪",
            73: "中雪",
            75: "大雪",
            77: "雪粒",
            80: "小阵雨（局部）",
            81: "中阵雨（局部）",
            82: "大阵雨（局部）",
            85: "小雪（局部）",
            86: "大雪（局部）",
            95: "雷阵雨",
            96: "雷阵雨带小冰雹",
            99: "雷阵雨带大冰雹"
        }
        weather_desc = weather_desc_map.get(weather_code, f"未知({weather_code})")

        # Step 4: 构造返回字典
        result = {
            "location": city,
            "weather": weather_desc,
            "temperature": current.get("temperature"),      # °C
            "windspeed": current.get("windspeed"),          # km/h
            "winddirection": current.get("winddirection")   # degrees
        }

        return result

    except requests.exceptions.RequestException as e:
        return {"error": f"网络请求失败: {str(e)}"}
    except ValueError as e:
        return {"error": f"数据解析错误: {str(e)}"}
    except Exception as e:
        return {"error": f"未知错误: {str(e)}"}