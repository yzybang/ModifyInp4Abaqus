import csv
import logging
from logging.handlers import RotatingFileHandler


def write_keywords(name, data):
    """
    将嵌套list写入csv文件中
    :param name: 文件名
    :param data: 嵌套list
    :return:
    """
    with open(name + '.csv', 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerows(data)


logger = logging.getLogger(__name__)

handler = RotatingFileHandler(
    "match_keyword.log",
    maxBytes=2 * 1024 * 1024,
    backupCount=1,  # 保留1个备份文件
    encoding='utf-8'
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[handler]
)
