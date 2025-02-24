"rt0108_sparse_a1": sparse(short_click_same_cat3_price_list[0], col_id=600),
"rt0108_sparse_a2": sparse(middle_click_same_cat3_price_list[0], col_id=600),
"rt0108_sparse_a3": sparse(rt_click_same_cat3_price_list[0], col_id=600),
"rt0108_sparse_a4": sparse(short_addcart_same_cat3_price_list[0], col_id=600),
"rt0108_sparse_a5": sparse(middle_addcart_same_cat3_price_list[0], col_id=600),
"rt0108_sparse_a6": sparse(rt_addcart_same_cat3_price_list[0], col_id=600),
"rt0108_sparse_a7": sparse(short_order_same_cat3_price_list[0], col_id=600),
"rt0108_sparse_a8": sparse(middle_order_same_cat3_price_list[0], col_id=600),
"rt0108_sparse_a9": sparse(rt_order_same_cat3_price_list[0], col_id=600),
"rt0108_sparse_a10": sparse(short_click_same_cat3_brand_price_list[0], col_id=600),
"rt0108_sparse_a11": sparse(rt_click_same_cat3_brand_price_list[0], col_id=600),
"rt0108_sparse_a12": sparse(middle_click_same_cat3_brand_price_list[0], col_id=600),
"rt0108_sparse_a13": sparse(short_cart_same_cat3_brand_price_list[0], col_id=600),
"rt0108_sparse_a14": sparse(rt_cart_same_cat3_brand_price_list[0], col_id=600),
"rt0108_sparse_a15": sparse(middle_cart_same_cat3_brand_price_list[0], col_id=600),
"rt0108_sparse_a16": sparse(short_order_same_cat3_brand_price_list[0], col_id=600),
"rt0108_sparse_a17": sparse(rt_order_same_cat3_brand_price_list[0], col_id=600),
"rt0108_sparse_a18": sparse(middle_order_same_cat3_brand_price_list[0], col_id=600),
"rt0108_sparse_seq_l_addcart_cat3_brand_level_cnt": sparse_seq(l_addcart_cat3_brand_level_cnt, 603, fixed_length=50,
                                                               field_func=lambda x: segment(x, price_level_cnt_bucket)),
"rt0108_sparse_seq_l_addcart_cat3_level_cnt": sparse_seq(l_addcart_cat3_level_cnt, 603, fixed_length=50,
                                                         field_func=lambda x: segment(x, price_level_cnt_bucket)),
"rt0108_sparse_seq_l_click_cat3_brand_level_cnt": sparse_seq(l_click_cat3_brand_level_cnt, 603, fixed_length=50,
                                                             field_func=lambda x: segment(x, price_level_cnt_bucket)),
"rt0108_sparse_seq_l_click_cat3_level_cnt": sparse_seq(l_click_cat3_level_cnt, 603, fixed_length=50,
                                                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
"rt0108_sparse_seq_l_order_cat3_brand_level_cnt": sparse_seq(l_order_cat3_brand_level_cnt, 603, fixed_length=50,
                                                             field_func=lambda x: segment(x, price_level_cnt_bucket)),
"rt0108_sparse_seq_l_order_cat3_level_cnt": sparse_seq(l_order_cat3_level_cnt, 603, fixed_length=50,
                                                       field_func=lambda x: segment(x, price_level_cnt_bucket)),
"rt0108_sparse_seq_rt_addcart_cat3_brand_level_cnt": sparse_seq(rt_addcart_cat3_brand_level_cnt, 603, fixed_length=50,
                                                                field_func=lambda x: segment(x,
                                                                                             rt_price_level_cnt_bucket)),
"rt0108_sparse_seq_rt_addcart_cat3_level_cnt": sparse_seq(rt_addcart_cat3_level_cnt, 603, fixed_length=50,
                                                          field_func=lambda x: segment(x, rt_price_level_cnt_bucket)),
"rt0108_sparse_seq_rt_click_cat3_brand_level_cnt": sparse_seq(rt_click_cat3_brand_level_cnt, 603, fixed_length=50,
                                                              field_func=lambda x: segment(x,
                                                                                           rt_price_level_cnt_bucket)),
"rt0108_sparse_seq_rt_click_cat3_level_cnt": sparse_seq(rt_click_cat3_level_cnt, 603, fixed_length=50,
                                                        field_func=lambda x: segment(x, rt_price_level_cnt_bucket)),
"rt0108_sparse_seq_rt_order_cat3_brand_level_cnt": sparse_seq(rt_order_cat3_brand_level_cnt, 603, fixed_length=50,
                                                              field_func=lambda x: segment(x,
                                                                                           rt_price_level_cnt_bucket)),
"rt0108_sparse_seq_rt_order_cat3_level_cnt": sparse_seq(rt_order_cat3_level_cnt, 603, fixed_length=50,
                                                        field_func=lambda x: segment(x, rt_price_level_cnt_bucket)),
"rt0108_sparse_cat3_brand_quantile_90_10": sparse(qp_cat3_max, qp_brand_max, segment(
    query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10, price_bucket, start=-1), col_id=614),
"rt0108_sparse_cat3_brand_quantile_90_25": sparse(qp_cat3_max, qp_brand_max, segment(
    query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25, price_bucket, start=-1), col_id=614),
"rt0108_sparse_cat3_brand_quantile_90_50": sparse(qp_cat3_max, qp_brand_max, segment(
    query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50, price_bucket, start=-1), col_id=614),
"rt0108_sparse_cat3_brand_quantile_90_75": sparse(qp_cat3_max, qp_brand_max, segment(
    query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75, price_bucket, start=-1), col_id=614),
"rt0108_sparse_cat3_brand_quantile_75_10": sparse(qp_cat3_max, qp_brand_max, segment(
    query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10, price_bucket, start=-1), col_id=614),
"rt0108_sparse_cat3_brand_quantile_75_25": sparse(qp_cat3_max, qp_brand_max, segment(
    query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25, price_bucket, start=-1), col_id=614),
"rt0108_sparse_cat3_brand_quantile_75_50": sparse(qp_cat3_max, qp_brand_max, segment(
    query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50, price_bucket, start=-1), col_id=614),
"rt0108_sparse_cat3_brand_quantile_50_10": sparse(qp_cat3_max, qp_brand_max, segment(
    query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10, price_bucket, start=-1), col_id=614),
"rt0108_sparse_cat3_brand_quantile_50_25": sparse(qp_cat3_max, qp_brand_max, segment(
    query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25, price_bucket, start=-1), col_id=614),
"rt0108_sparse_cat3_brand_quantile_25_10": sparse(qp_cat3_max, qp_brand_max, segment(
    query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10, price_bucket, start=-1), col_id=614),
"rt0108_sparse_cat3_brand_quantile_90_10_div": sparse(qp_cat3_max, qp_brand_max, segment(
    (query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=615),
"rt0108_sparse_cat3_brand_quantile_90_25_div": sparse(qp_cat3_max, qp_brand_max, segment(
    (query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=615),
"rt0108_sparse_cat3_brand_quantile_90_50_div": sparse(qp_cat3_max, qp_brand_max, segment(
    (query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=615),
"rt0108_sparse_cat3_brand_quantile_90_75_div": sparse(qp_cat3_max, qp_brand_max, segment(
    (query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=615),
"rt0108_sparse_cat3_brand_quantile_75_10_div": sparse(qp_cat3_max, qp_brand_max, segment(
    (query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=615),
"rt0108_sparse_cat3_brand_quantile_75_25_div": sparse(qp_cat3_max, qp_brand_max, segment(
    (query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=615),
"rt0108_sparse_cat3_brand_quantile_75_50_div": sparse(qp_cat3_max, qp_brand_max, segment(
    (query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=615),
"rt0108_sparse_cat3_brand_quantile_50_10_div": sparse(qp_cat3_max, qp_brand_max, segment(
    (query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=615),
"rt0108_sparse_cat3_brand_quantile_50_25_div": sparse(qp_cat3_max, qp_brand_max, segment(
    (query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=615),
"rt0108_sparse_cat3_brand_quantile_25_10_div": sparse(qp_cat3_max, qp_brand_max, segment(
    (query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=615),
"rt0108_sparse_cat3_quantile_90_10": sparse(qp_cat3_max, segment(
    query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10, price_bucket, start=-1), col_id=612),
"rt0108_sparse_cat3_quantile_90_25": sparse(qp_cat3_max, segment(
    query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25, price_bucket, start=-1), col_id=612),
"rt0108_sparse_cat3_quantile_90_50": sparse(qp_cat3_max, segment(
    query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50, price_bucket, start=-1), col_id=612),
"rt0108_sparse_cat3_quantile_90_75": sparse(qp_cat3_max, segment(
    query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75, price_bucket, start=-1), col_id=612),
"rt0108_sparse_cat3_quantile_75_10": sparse(qp_cat3_max, segment(
    query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10, price_bucket, start=-1), col_id=612),
"rt0108_sparse_cat3_quantile_75_25": sparse(qp_cat3_max, segment(
    query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25, price_bucket, start=-1), col_id=612),
"rt0108_sparse_cat3_quantile_75_50": sparse(qp_cat3_max, segment(
    query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50, price_bucket, start=-1), col_id=612),
"rt0108_sparse_cat3_quantile_50_10": sparse(qp_cat3_max, segment(
    query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10, price_bucket, start=-1), col_id=612),
"rt0108_sparse_cat3_quantile_50_25": sparse(qp_cat3_max, segment(
    query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25, price_bucket, start=-1), col_id=612),
"rt0108_sparse_cat3_quantile_25_10": sparse(qp_cat3_max, segment(
    query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10, price_bucket, start=-1), col_id=612),
"rt0108_sparse_cat3_quantile_90_10_div": sparse(qp_cat3_max, segment(
    (query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=613),
"rt0108_sparse_cat3_quantile_90_25_div": sparse(qp_cat3_max, segment(
    (query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=613),
"rt0108_sparse_cat3_quantile_90_50_div": sparse(qp_cat3_max, segment(
    (query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=613),
"rt0108_sparse_cat3_quantile_90_75_div": sparse(qp_cat3_max, segment(
    (query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=613),
"rt0108_sparse_cat3_quantile_75_10_div": sparse(qp_cat3_max, segment(
    (query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=613),
"rt0108_sparse_cat3_quantile_75_25_div": sparse(qp_cat3_max, segment(
    (query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=613),
"rt0108_sparse_cat3_quantile_75_50_div": sparse(qp_cat3_max, segment(
    (query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=613),
"rt0108_sparse_cat3_quantile_50_10_div": sparse(qp_cat3_max, segment(
    (query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=613),
"rt0108_sparse_cat3_quantile_50_25_div": sparse(qp_cat3_max, segment(
    (query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=613),
"rt0108_sparse_cat3_quantile_25_10_div": sparse(qp_cat3_max, segment(
    (query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,
    price_variance_bucket, start=-1), col_id=613),
"rt0108_sparse_middle_addcart_same_cat3_brand_price_min": sparse(
    segment(middle_addcart_same_cat3_brand_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_addcart_same_cat3_brand_price_max": sparse(
    segment(middle_addcart_same_cat3_brand_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_addcart_same_cat3_brand_price_avg": sparse(
    segment(middle_addcart_same_cat3_brand_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_addcart_same_cat3_brand_price_variance": sparse(
    segment(middle_addcart_same_cat3_brand_price_variance / middle_addcart_same_cat3_brand_price_avg,
            price_variance_bucket, start=-1), col_id=602),
"rt0108_sparse_middle_addcart_same_cat3_price_min": sparse(
    segment(middle_addcart_same_cat3_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_addcart_same_cat3_price_max": sparse(
    segment(middle_addcart_same_cat3_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_addcart_same_cat3_price_avg": sparse(
    segment(middle_addcart_same_cat3_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_addcart_same_cat3_price_variance": sparse(
    segment(middle_addcart_same_cat3_price_variance / middle_addcart_same_cat3_price_avg, price_variance_bucket,
            start=-1), col_id=602),
"rt0108_sparse_middle_click_same_cat3_brand_price_min": sparse(
    segment(middle_click_same_cat3_brand_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_click_same_cat3_brand_price_max": sparse(
    segment(middle_click_same_cat3_brand_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_click_same_cat3_brand_price_avg": sparse(
    segment(middle_click_same_cat3_brand_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_click_same_cat3_brand_price_variance": sparse(
    segment(middle_click_same_cat3_brand_price_variance / middle_click_same_cat3_brand_price_avg, price_variance_bucket,
            start=-1), col_id=602),
"rt0108_sparse_middle_click_same_cat3_price_min": sparse(
    segment(middle_click_same_cat3_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_click_same_cat3_price_max": sparse(
    segment(middle_click_same_cat3_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_click_same_cat3_price_avg": sparse(
    segment(middle_click_same_cat3_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_click_same_cat3_price_variance": sparse(
    segment(middle_click_same_cat3_price_variance / middle_click_same_cat3_price_avg, price_variance_bucket, start=-1),
    col_id=602),
"rt0108_sparse_middle_order_same_cat3_brand_price_min": sparse(
    segment(middle_order_same_cat3_brand_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_order_same_cat3_brand_price_max": sparse(
    segment(middle_order_same_cat3_brand_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_order_same_cat3_brand_price_avg": sparse(
    segment(middle_order_same_cat3_brand_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_order_same_cat3_brand_price_variance": sparse(
    segment(middle_order_same_cat3_brand_price_variance / middle_order_same_cat3_brand_price_avg, price_variance_bucket,
            start=-1), col_id=602),
"rt0108_sparse_middle_order_same_cat3_price_min": sparse(
    segment(middle_order_same_cat3_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_order_same_cat3_price_max": sparse(
    segment(middle_order_same_cat3_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_order_same_cat3_price_avg": sparse(
    segment(middle_order_same_cat3_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_middle_order_same_cat3_price_variance": sparse(
    segment(middle_order_same_cat3_price_variance / middle_order_same_cat3_price_avg, price_variance_bucket, start=-1),
    col_id=602),
"rt0108_sparse_quantile_90_10": sparse(
    segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10, price_bucket, start=-1), col_id=610),
"rt0108_sparse_quantile_90_25": sparse(
    segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25, price_bucket, start=-1), col_id=610),
"rt0108_sparse_quantile_90_50": sparse(
    segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50, price_bucket, start=-1), col_id=610),
"rt0108_sparse_quantile_90_75": sparse(
    segment(query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75, price_bucket, start=-1), col_id=610),
"rt0108_sparse_quantile_75_10": sparse(
    segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10, price_bucket, start=-1), col_id=610),
"rt0108_sparse_quantile_75_25": sparse(
    segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25, price_bucket, start=-1), col_id=610),
"rt0108_sparse_quantile_75_50": sparse(
    segment(query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50, price_bucket, start=-1), col_id=610),
"rt0108_sparse_quantile_50_10": sparse(
    segment(query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10, price_bucket, start=-1), col_id=610),
"rt0108_sparse_quantile_50_25": sparse(
    segment(query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25, price_bucket, start=-1), col_id=610),
"rt0108_sparse_quantile_25_10": sparse(
    segment(query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10, price_bucket, start=-1), col_id=610),
"rt0108_sparse_quantile_90_10_div": sparse(
    segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,
            price_variance_bucket, start=-1), col_id=611),
"rt0108_sparse_quantile_90_25_div": sparse(
    segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,
            price_variance_bucket, start=-1), col_id=611),
"rt0108_sparse_quantile_90_50_div": sparse(
    segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,
            price_variance_bucket, start=-1), col_id=611),
"rt0108_sparse_quantile_90_75_div": sparse(
    segment((query_avg_price.query_quantile_90 - query_avg_price.query_quantile_75) / query_avg_price.query_quantile_90,
            price_variance_bucket, start=-1), col_id=611),
"rt0108_sparse_quantile_75_10_div": sparse(
    segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,
            price_variance_bucket, start=-1), col_id=611),
"rt0108_sparse_quantile_75_25_div": sparse(
    segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,
            price_variance_bucket, start=-1), col_id=611),
"rt0108_sparse_quantile_75_50_div": sparse(
    segment((query_avg_price.query_quantile_75 - query_avg_price.query_quantile_50) / query_avg_price.query_quantile_90,
            price_variance_bucket, start=-1), col_id=611),
"rt0108_sparse_quantile_50_10_div": sparse(
    segment((query_avg_price.query_quantile_50 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,
            price_variance_bucket, start=-1), col_id=611),
"rt0108_sparse_quantile_50_25_div": sparse(
    segment((query_avg_price.query_quantile_50 - query_avg_price.query_quantile_25) / query_avg_price.query_quantile_90,
            price_variance_bucket, start=-1), col_id=611),
"rt0108_sparse_quantile_25_10_div": sparse(
    segment((query_avg_price.query_quantile_25 - query_avg_price.query_quantile_10) / query_avg_price.query_quantile_90,
            price_variance_bucket, start=-1), col_id=611),
"rt0108_sparse_rt_addcart_same_cat3_brand_price_min": sparse(
    segment(rt_addcart_same_cat3_brand_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_rt_addcart_same_cat3_brand_price_max": sparse(
    segment(rt_addcart_same_cat3_brand_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_rt_addcart_same_cat3_brand_price_avg": sparse(
    segment(rt_addcart_same_cat3_brand_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_rt_addcart_same_cat3_brand_price_variance": sparse(
    segment(rt_addcart_same_cat3_brand_price_variance / rt_addcart_same_cat3_brand_price_avg, price_variance_bucket,
            start=-1), col_id=602),
"rt0108_sparse_rt_addcart_same_cat3_price_min": sparse(segment(rt_addcart_same_cat3_price_min, price_bucket, start=-1),
                                                       col_id=601),
"rt0108_sparse_rt_addcart_same_cat3_price_max": sparse(segment(rt_addcart_same_cat3_price_max, price_bucket, start=-1),
                                                       col_id=601),
"rt0108_sparse_rt_addcart_same_cat3_price_avg": sparse(segment(rt_addcart_same_cat3_price_avg, price_bucket, start=-1),
                                                       col_id=601),
"rt0108_sparse_rt_addcart_same_cat3_price_variance": sparse(
    segment(rt_addcart_same_cat3_price_variance / rt_addcart_same_cat3_price_avg, price_variance_bucket, start=-1),
    col_id=602),
"rt0108_sparse_rt_click_same_cat3_brand_price_min": sparse(
    segment(rt_click_same_cat3_brand_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_rt_click_same_cat3_brand_price_max": sparse(
    segment(rt_click_same_cat3_brand_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_rt_click_same_cat3_brand_price_avg": sparse(
    segment(rt_click_same_cat3_brand_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_rt_click_same_cat3_brand_price_variancee": sparse(
    segment(rt_click_same_cat3_brand_price_variance / rt_click_same_cat3_brand_price_avg, price_variance_bucket,
            start=-1), col_id=602),
"rt0108_sparse_rt_click_same_cat3_price_min": sparse(segment(rt_click_same_cat3_price_min, price_bucket, start=-1),
                                                     col_id=601),
"rt0108_sparse_rt_click_same_cat3_price_max": sparse(segment(rt_click_same_cat3_price_max, price_bucket, start=-1),
                                                     col_id=601),
"rt0108_sparse_rt_click_same_cat3_price_avg": sparse(segment(rt_click_same_cat3_price_avg, price_bucket, start=-1),
                                                     col_id=601),
"rt0108_sparse_rt_click_same_cat3_price_variance": sparse(
    segment(rt_click_same_cat3_price_variance / rt_click_same_cat3_price_avg, price_variance_bucket, start=-1),
    col_id=602),
"rt0108_sparse_rt_order_same_cat3_price_min": sparse(segment(rt_order_same_cat3_price_min, price_bucket, start=-1),
                                                     col_id=601),
"rt0108_sparse_rt_order_same_cat3_price_max": sparse(segment(rt_order_same_cat3_price_max, price_bucket, start=-1),
                                                     col_id=601),
"rt0108_sparse_rt_order_same_cat3_price_avg": sparse(segment(rt_order_same_cat3_price_avg, price_bucket, start=-1),
                                                     col_id=601),
"rt0108_sparse_rt_order_same_cat3_price_variance": sparse(
    segment(rt_order_same_cat3_price_variance / rt_order_same_cat3_price_avg, price_variance_bucket, start=-1),
    col_id=602),
"rt0108_sparse_rt_order_same_cat3_brand_price_min": sparse(
    segment(rt_order_same_cat3_brand_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_rt_order_same_cat3_brand_price_max": sparse(
    segment(rt_order_same_cat3_brand_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_rt_order_same_cat3_brand_price_avg": sparse(
    segment(rt_order_same_cat3_brand_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_rt_order_same_cat3_brand_price_variance": sparse(
    segment(rt_order_same_cat3_brand_price_variance / rt_order_same_cat3_brand_price_avg, price_variance_bucket,
            start=-1), col_id=602),
"rt0108_sparse_short_addcart_same_cat3_brand_price_min": sparse(
    segment(short_addcart_same_cat3_brand_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_addcart_same_cat3_brand_price_max": sparse(
    segment(short_addcart_same_cat3_brand_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_addcart_same_cat3_brand_price_avg": sparse(
    segment(short_addcart_same_cat3_brand_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_addcart_same_cat3_brand_price_variance": sparse(
    segment(short_addcart_same_cat3_brand_price_variance / short_addcart_same_cat3_brand_price_avg,
            price_variance_bucket, start=-1), col_id=602),
"rt0108_sparse_short_addcart_same_cat3_price_min": sparse(
    segment(short_addcart_same_cat3_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_addcart_same_cat3_price_max": sparse(
    segment(short_addcart_same_cat3_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_addcart_same_cat3_price_avg": sparse(
    segment(short_addcart_same_cat3_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_addcart_same_cat3_price_variance": sparse(
    segment(short_addcart_same_cat3_price_variance / short_addcart_same_cat3_price_avg, price_variance_bucket,
            start=-1), col_id=602),
"rt0108_sparse_short_click_same_cat3_brand_price_min": sparse(
    segment(short_click_same_cat3_brand_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_click_same_cat3_brand_price_max": sparse(
    segment(short_click_same_cat3_brand_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_click_same_cat3_brand_price_avg": sparse(
    segment(short_click_same_cat3_brand_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_click_same_cat3_brand_price_variance": sparse(
    segment(short_click_same_cat3_brand_price_variance / short_click_same_cat3_brand_price_avg, price_variance_bucket,
            start=-1), col_id=602),
"rt0108_sparse_short_click_same_cat3_price_min": sparse(
    segment(short_click_same_cat3_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_click_same_cat3_price_max": sparse(
    segment(short_click_same_cat3_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_click_same_cat3_price_avg": sparse(
    segment(short_click_same_cat3_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_click_same_cat3_price_variance": sparse(
    segment(short_click_same_cat3_price_variance / short_click_same_cat3_price_avg, price_variance_bucket, start=-1),
    col_id=602),
"rt0108_sparse_short_order_same_cat3_brand_price_min": sparse(
    segment(short_order_same_cat3_brand_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_order_same_cat3_brand_price_max": sparse(
    segment(short_order_same_cat3_brand_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_order_same_cat3_brand_price_avg": sparse(
    segment(short_order_same_cat3_brand_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_order_same_cat3_brand_price_variance": sparse(
    segment(short_order_same_cat3_brand_price_variance / short_order_same_cat3_brand_price_avg, price_variance_bucket,
            start=-1), col_id=602),
"rt0108_sparse_short_order_same_cat3_price_min": sparse(
    segment(short_order_same_cat3_price_min, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_order_same_cat3_price_max": sparse(
    segment(short_order_same_cat3_price_max, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_order_same_cat3_price_avg": sparse(
    segment(short_order_same_cat3_price_avg, price_bucket, start=-1), col_id=601),
"rt0108_sparse_short_order_same_cat3_price_variance": sparse(
    segment(short_order_same_cat3_price_variance / short_order_same_cat3_price_avg, price_variance_bucket, start=-1),
    col_id=602),
