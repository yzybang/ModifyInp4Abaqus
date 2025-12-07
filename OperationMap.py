from EditMode import equeation2coupling, con2coupling
from ModifyFunc import file_paths, match_keyword, chunk, open_inp_file
from utils import base_map, edit_keyword, mode_list
from fuzzywuzzy import process
import re


def edit_chunk(best_match, segs_dict, mode_list):
    """
    编辑匹配到inp内容，提取主从节点
    :param best_match: 匹配到关键词
    :param segs_dict:  chunk切片
    :param mode_list: 匹配模式
    :return: 从节点 str， 主节点 str
    """
    segs_list = segs_dict[best_match[0]]
    mode_list = mode_list
    matched_str = process.extractOne(best_match[0], mode_list)[0]
    matched_index = mode_list.index(matched_str)
    if matched_index == 0:
        nodes, ref_node = equeation2coupling(segs_list[1:])
        return nodes, ref_node
    if matched_index == 1:
        nodes, ref_node = con2coupling(segs_list[1:])
        return nodes, ref_node


def find_placeholders(data, pattern=r'_[A-Z][A-Z0-9_]*_'):
    """
    查找base_map中所有占位符，规律_XXX_
    :param data: base_map
    :param pattern:
    :return: set
    """
    placeholders = set()
    regex = re.compile(pattern)

    def _search(obj):
        if isinstance(obj, dict):
            for value in obj.values():
                _search(value)
        elif isinstance(obj, list):
            for item in obj:
                _search(item)
        elif isinstance(obj, str):
            # 如果字符串本身匹配模式，则将其添加到集合中
            if regex.fullmatch(obj):
                placeholders.add(obj)
            # 否则，检查字符串内部是否包含匹配模式的子串
            else:
                matches = regex.findall(obj)
                placeholders.update(matches)

    _search(data)
    return placeholders


def replace_placeholders(data, var_dict):
    """
    递归遍历数据结构，替换字符串中的占位符
    :param data: base_map
    :param var_dict: dict 键为占位符，值为替换值
    :return: 替换后的map
    """
    if isinstance(data, dict):
        return {key: replace_placeholders(value, var_dict) for key, value in data.items()}
    elif isinstance(data, list):
        return [replace_placeholders(item, var_dict) for item in data]
    elif isinstance(data, str):
        result = data
        for placeholder, value in var_dict.items():
            result = result.replace(placeholder, str(value))
        return result
    else:
        return data


placeholders = list(find_placeholders(base_map))


def name_map(path, base_map, **kwargs):
    """
    替换map值并重新对inp命名
    1.仅修改主从节点：保持原inp名
    2.修改其他位置（尤其批量修改）：原inp名加other_placeholder中的键名
    :param path: 绝对路径
    :param base_map:
    :param kwargs: other_placeholder输入
    :return: 嵌套dict，即inp文件名：修改map
    """
    name_operation_map = {}
    name, content = open_inp_file(path)
    segs_dict = chunk(content)
    best_match, _ = match_keyword(edit_keyword, segs_dict)
    if len(placeholders) == 0:
        name_operation_map[name] = base_map
    else:
        var_dict = {}
        if len(edit_keyword) == 1 and '_NODES_' in placeholders and '_REF_NODE_' in placeholders:
            nodes, ref_node = edit_chunk(best_match, chunk(content), mode_list)
            var_dict['_NODES_'] = nodes
            var_dict['_REF_NODE_'] = ref_node
            operation_map = replace_placeholders(base_map, var_dict)
            if len([x for x in placeholders if x not in ('_NODES_', '_REF_NODE_')]) == 1 and kwargs:
                other_placeholder = [x for x in placeholders if x not in ('_NODES_', '_REF_NODE_')][0]
                for map_name, value in kwargs.items():
                    var_dict[other_placeholder] = value
                    operation_map = replace_placeholders(base_map, var_dict)
                    name_map = name + '_' + map_name
                    name_operation_map[name_map] = operation_map
            else:
                name_operation_map[name] = operation_map
    return name_operation_map


# 测试
# name_operation_map = name_map(file_paths[-1], base_map)
