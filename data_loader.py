"""
使用akshare获取外部数据
"""
import numpy as np
import akshare as ak
import pandas as pd
from typing import List


def get_stock_codes() -> List:
    """
    获取股票的代码
    :return: 含有股票代码的list
    """
    return list(ak.stock_zh_a_spot_em()['代码'][:100])


def get_data(stock_code_list: list) -> pd.DataFrame:
    """
    :param stock_code_list: 含有股票代码的列表
    :return: 股票的qfq的价格数据
    """
    all_data = pd.DataFrame()
    dataframes = []
    for i in stock_code_list:
        stock_data = ak.stock_zh_a_hist(
            symbol=i,
            adjust='qfq'
        )
        dataframes.append(stock_data)
    if dataframes:
        all_data = pd.concat(dataframes, ignore_index=True)
    return all_data


def rename_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    标准化列名
    :param df: 原始数据框
    :return: 重命名后的数据框
    """
    df = df.rename(columns={
        "股票代码": 'ticker',
        "日期": "date",
        "开盘": "open",
        "最高": "high",
        "最低": "low",
        "收盘": "close",
        "成交量": "volume"
    })
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    # 重命名列
    df = rename_columns(df)
    # 转换日期格式
    df['date'] = pd.to_datetime(df['date'])
    df.set_index('date', inplace=True)


def calculate_log_price_corr(df: pd.DataFrame) -> pd.DataFrame:
    """
    计算对数收益和股票间的相关性
    :param df: 带有收盘价的df
    :return: 返回对数收益和相关系数
    """
    # 转成宽格式
    wide_df = df.pivot(
        index='date',
        columns='ticker',
        values='close'
    )
    # 计算对数收益率
    log_return = np.log(wide_df / wide_df.shift(1))
    log_return = log_return.dropna()
    return log_return


if __name__ == '__main__':
    l = ['301668', '920015', '300080', '688148']
    print(get_data(l))
