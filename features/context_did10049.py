from fepie.frontend.api import *
from fepie.frontend.ast.save import FeatureExtract
from fepie.frontend.ast.primitive import *
from schema.context import ContextSchema

def create_context_features(context: ContextSchema, fe: FeatureExtract):
    v = I32.variable(-1)
    fe.save_by_dict(
        {
            # "context_10049_sparse_weekend": sparse(context.is_weekend, col_id=201),
            # "context_10049_sparse_weekday": sparse(context.weekday, col_id=202),
            # "context_10049_sparse_hh24": sparse(context.hh24, col_id=203),
            # "context_10049_sparse_city_id": sparse(context.city_id, col_id=204),
            # "context_10049_sparse_area_id": sparse(context.area_id, col_id=204),
            # "context_10049_sparse_avg_temp": sparse(segment(context.avg_temp, [-40, -35, -30, -25, -20, -15, -10, -5, 0, 5, 10, 15, 20, 25, 30, 35, 40], start=-1), col_id=205),
            # "context_10049_sparse_clothes_level": sparse(context.clothes_level, col_id=206),
            # "context_10049_sparse_week_avg_temp": sparse(segment(context.week_avg_temp, [-40, -35, -30, -25, -20, -15, -10, -5, 0, 5, 10, 15, 20, 25, 30, 35, 40], start=-1), col_id=207),
            # "context_10049_sparse_week_clothes_level": sparse(context.week_clothes_level, col_id=208),
            # "context_10049_sparse_os": sparse(context.os, col_id=209),
            # "context_10049_sparse_os_version": sparse(context.os_version, col_id=210),
            # "context_10049_sparse_network_type": sparse(context.network_type, col_id=211),
            # "context_10049_sparse_app_platform": sparse(context.app_platform, col_id=212),
            # "context_10049_sparse_manufacturer": sparse(context.manufacturer, col_id=213),
            # "context_10049_sparse_phone_model": sparse(context.phone_model, col_id=214),
            # "context_10049_sparse_scene": sparse(context.scene, col_id=215),
            # "context_10049_sparse_time_of_day": sparse(context.time_of_day, col_id=216),
            # "context_10049_sparse_day_of_year": sparse(context.day_of_year, col_id=217),
            # "context_10049_sparse_week_of_year": sparse(context.week_of_year, col_id=218),
            # "context_10049_sparse_season": sparse(context.season, col_id=219),
            # "context_10049_sparse_page": sparse(cond(context.page_limit > 0,cond_true=lambda: v.set(cast(context.page_offset / context.page_limit, I32))),col_id=220),
            # 以上是特征没有精简过的版本，20250224更改
            "context_10049_sparse_hh24": sparse(context.hh24, col_id=203),
            "context_10049_sparse_area_id": sparse(context.area_id, col_id=204),
            "context_10049_sparse_os_version": sparse(context.os_version, col_id=210),
            "context_10049_sparse_manufacturer": sparse(context.manufacturer, col_id=213),
            "context_10049_sparse_phone_model": sparse(context.phone_model, col_id=214),
            "context_10049_sparse_scene": sparse(context.scene, col_id=215),
            "context_10049_sparse_time_of_day": sparse(context.time_of_day, col_id=216),
            "context_10049_sparse_page": sparse(cond(context.page_limit > 0, cond_true=lambda: v.set(cast(context.page_offset / context.page_limit, I32))), col_id=220),
            # 20250508为了验证线上线下一致性
            "request_id": cast(cast(context.request_id, I64), UI64),
            'hh24':cast(cast(context.hh24, I64), UI64),
            'context_timestamp':context.timestamp


        }
    )
