from fepie.frontend.api import *
from fepie.frontend.ast.repeated import *
from fepie.frontend.ast.primitive import *
from fepie.frontend.ast.save import FeatureExtract
from schema.QueryPrice import QueryPriceSchema
from schema.QueryFeedback import QueryFeedbackSchema
from schema.query_process_info import QueryProcessInfoSchema
from schema.QueryAvgPrice import QueryAvgPriceSchema


def create_query_avg_price_feature(query_avg_price: QueryAvgPriceSchema,fe: FeatureExtract):


    fe.save_by_dict(
        {

            "qprice_10187_dense_query_quantile_10": query_avg_price.query_quantile_10,
            "qprice_10187_dense_query_quantile_25": query_avg_price.query_quantile_25,
            "qprice_10187_dense_query_quantile_50": query_avg_price.query_quantile_50,
            "qprice_10187_dense_query_quantile_75": query_avg_price.query_quantile_75,
            "qprice_10187_dense_query_quantile_90": query_avg_price.query_quantile_90,
            # fe528有
            # "qprice_10187_dense_query_medium_price_14": query_avg_price.query_medium_price_14,

        }
    )
