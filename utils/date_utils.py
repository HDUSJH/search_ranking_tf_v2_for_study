from datetime import datetime


def parse_to_ts(dt):
    # dt格式为 yyyymmdd
    # 使用 datetime.strptime() 函数将字符串解析为 datetime 对象
    date_object = datetime.strptime(dt, "%Y%m%d")

    # 使用 datetime.timestamp() 函数将 datetime 对象转换为时间戳
    timestamp = int(date_object.timestamp())
    return timestamp
