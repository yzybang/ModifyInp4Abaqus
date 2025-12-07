"""
以下为编辑块中使用的各种模式
"""

def equeation2coupling(lst, chunk_size=4):
    """
    EQUATION段中提取主节点及从节点
    :param lst:单个list
    :param chunk_size:
    :return:从节点list，主节点int
    """
    chunks = [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]
    nodes = ", ".join(s for s in set([chunk[1].split(',')[0] for chunk in chunks if len(chunk) > 1]))
    ref_node = chunks[0][3].split(',')[0]
    return nodes, ref_node


def con2coupling(lst):
    nodes = ", ".join(s for s in set([x.split(',')[2] for x in lst]))
    ref_node = list(set([x.split(',')[1] for x in lst]))[0]
    return nodes, ref_node
