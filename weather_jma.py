import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
import pytz

JST = pytz.timezone("Asia/Tokyo")

# 気象庁のXMLデータURL例（大阪府）
BASE_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/"

# 地域コード例（大阪府=270000）
CITY_CODES = {
    "彦根": "250000",
    "大阪": "270000",
    "東京": "130000",
    # 必要に応じて追加
}

def get_weather(city_name: str):
    city_code = CITY_CODES.get(city_name)
    if not city_code:
        return f"{city_name} の位置情報が見つかりませんでした。"

    url = f"{BASE_URL}{city_code}.xml"
    try:
        res = requests.get(url)
        res.encoding = res.apparent_encoding
    except:
        return f"天気情報の取得に失敗しました。"

    root = ET.fromstring(res.text)
    now = datetime.now(JST)
    today = now.date()
    tomorrow = today + timedelta(days=1)

    temps_today = []
    temps_tomorrow = []
    pops = {}  # 時間ごとの降水確率

    for time_series in root.findall(".//timeSeries"):
        # 気温情報
        if time_series.attrib.get("type") == "temperature":
            for time_def in time_series.findall("timeDef"):
                for temp in time_series.findall("value"):
                    datetime_str = temp.attrib.get("time")
                    if datetime_str:
                        dt = datetime.strptime(datetime_str, "%Y-%m-%dT%H:%M:%S%z").astimezone(JST)
                        if dt.date() == today:
                            temps_today.append(float(temp.text))
                        elif dt.date() == tomorrow:
                            temps_tomorrow.append(float(temp.text))

        # 降水確率情報
        if time_series.attrib.get("type") == "precipitationProbability":
            for time_def, pop_elem in zip(time_series.findall("timeDef"), time_series.findall("value")):
                start_str = time_def.attrib.get("start")
                if start_str:
                    dt = datetime.strptime(start_str, "%Y-%m-%dT%H:%M:%S%z").astimezone(JST)
                    if dt.date() == today or dt.date() == tomorrow:
                        hour = dt.hour
                        pops[hour] = pop_elem.text

    msg = f"{city_name} の天気情報:\n"

    if temps_today:
        msg += f"今日の最高気温: {max(temps_today)}°C, 最低気温: {min(temps_today)}°C\n"
    if temps_tomorrow:
        msg += f"明日の最高気温: {max(temps_tomorrow)}°C, 最低気温: {min(temps_tomorrow)}°C\n"

    msg += "\n3時間ごとの降水確率:\n"
    for hour in range(0, 24, 3):
        if hour in pops:
            msg += f"{hour}時: {pops[hour]}%\n"

    return msg
