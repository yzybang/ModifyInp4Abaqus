import os
from CSVandLogging import logger
from fuzzywuzzy import process
from utils import root, target_dir, set_score



def find_inp_files(root, target_dir):
    """
    所有inp文件的绝对路径
    :param root: 根目录
    :param target_dir: 目标目录
    :return: 绝对路径构成的list
    """
    inp_paths = []
    target_folder_path = os.path.join(root, target_dir)
    for filename in os.listdir(target_folder_path):
        file_path = os.path.join(target_folder_path, filename)
        if os.path.isfile(file_path) and filename.endswith('.inp'):
            inp_paths.append(file_path)
    return inp_paths


def open_inp_file(file_path):
    """
    读取inp文件
    :param file_path: 单个路径str
    :return: name：单个文件名；content（list）：单个inp内容
    """
    try:
        name = os.path.splitext(os.path.basename(file_path))[0]
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read().split('\n')
    except Exception as e:
        print(f"处理文件 {file_path} 时发生错误: {e}")
    return name, content


def remove_spaces_and_lower(text):
    """
    剔除空格且字母小写
    :param text: 单个list
    :return: 空格且字母小写的结果
    """
    return text.replace(" ", "").lower()


def chunk(content_list):
    """
    将content分段
    :param content_list: list
    :return: 字典{”关键段名“：[关键段]}
    """
    result_lists = []
    # 临时列表，用于存放当前分组的数据
    current_group = []
    content_list = [element for element in content_list if not element.startswith('**')]
    for line in content_list:
        if line.startswith('*'):
            # 如果遇到一个新的以'*'开头的行，并且当前分组不为空，说明上一个分组结束了
            if current_group:
                result_lists.append(current_group)
                current_group = []
            # 将这个以'*'开头的行作为新分组的第一个元素
            current_group.append(line)
        else:
            # 如果不是以'*'开头，就将其添加到当前分组中
            current_group.append(line)

    if current_group:
        result_lists.append(current_group)
    # 转化为字典
    segs_dict = {}
    for chunk in result_lists:
        key = remove_spaces_and_lower(chunk[0])
        segs_dict[key] = chunk
    return segs_dict


def match_keyword(candidates, segs_dict, set_score=set_score):
    """
    匹配关键字段，用于后续操作
    :param candidates: 多个str组成list
    :param segs_dict: 经过chunk后{”关键段名“：[关键段]}
    :return: 匹配的关键字，多个str组成list
    """
    best_match = []
    best_index = []
    keywords = [key for key in segs_dict.keys()]
    for candidate in candidates:
        if not isinstance(candidate, str):
            error_msg = f"候选词非字符串格式: {candidate}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        else:
            candidate = remove_spaces_and_lower(candidate)
            match = process.extractOne(candidate, keywords)[0]
            score = process.extractOne(candidate, keywords)[1]
            logger.info(f"候选词 '{candidate}', 最佳匹配: '{match}', 匹配分数: {score}")
            if score <= set_score:
                warning_msg = f"候选词 '{candidate}' 与最佳匹配 '{match}' 相似度 {score} 低于阈值 {set_score}"
                logger.warning(warning_msg)
                raise ValueError(warning_msg)
            best_match.append(match)
            best_index.append(keywords.index(match))
    return best_match, best_index


def replace_keywords(best_match, add_dict):
    """
    将匹配关键字段替换到add_dict（即确保添加后保持chunk同样结构）
    :param best_match: list 匹配后字段
    :param best_index: list 序号
    :param add_dict: 输入的add_dict
    :return: 与add_dict格式相同
    """
    new_add_dict = {}
    for i, (_, v) in enumerate(add_dict.items()):
        new_add_dict[best_match[i]] = v
    return new_add_dict


def insert_keywords(keywords, insert_dicts, segs_dicts):
    """
    基于keywords的定位，在其后插入dict
    :param keywords: list 匹配校准完
    :param insert_dicts: 嵌套式dict
    :return: 新的segs_dict
    """
    new_segs_dicts = {}
    for key, value in segs_dicts.items():
        new_segs_dicts[key] = value
        if key in keywords:
            for insert_key, insert_value in insert_dicts[key].items():
                new_segs_dicts[insert_key] = insert_value
    return new_segs_dicts


def change_keyword(old_keyword, new_keyword, segs_dict, modify_mode):
    """
    替换（三种方式）
    仅关键字行、除了关键字行其他内容、包含关键字行的所有内容
    :param old_keyword: 旧关键字
    :param new_keyword: 新关键字str / 包含关键字的list
    :param segs_dict: 更新后的segs_dict
    :return:
    """
    new_segs_dict = {}
    if modify_mode == "str":
        for k, v in segs_dict.items():
            if k == old_keyword:
                new_segs_dict[new_keyword] = [new_keyword] + v[1:]
            else:
                new_segs_dict[k] = v
        return new_segs_dict
    if modify_mode == "list1":
        for k, v in segs_dict.items():
            if k == old_keyword:
                new_segs_dict[new_keyword[0]] = new_keyword
            else:
                new_segs_dict[k] = v
        return new_segs_dict
    if modify_mode == "list2":
        for k, v in segs_dict.items():
            if k == old_keyword:
                new_segs_dict[k] = [v[0]] + new_keyword
            else:
                new_segs_dict[k] = v
        return new_segs_dict


def process_content(segs_dict, operation_map):
    """
    正式处理inp文件
    :param segs_dict: chunk处理后结构
    :operation_map: 基于此，修改inp文件 dict结构
    :return: 预处理结果相同结构
    """
    for operation_mode, operation_content in operation_map.items():
        if operation_mode == "add":
            add_keywords, _ = match_keyword([v for v in operation_map["add"].keys()], segs_dict)
            new_insert_dicts = replace_keywords(add_keywords, operation_map["add"])
            segs_dict = insert_keywords(add_keywords, new_insert_dicts, segs_dict)
        if operation_mode == "modify":
            modify_keywords, _ = match_keyword(operation_map["modify"], segs_dict)
            new_modify_dicts = replace_keywords(modify_keywords, operation_map["modify"])
            for k, v in new_modify_dicts.items():
                if isinstance(v, str):
                    segs_dict = change_keyword(k, v, segs_dict, "str")
                if isinstance(v, list):
                    if v[0].startswith('*'):
                        segs_dict = change_keyword(k, v, segs_dict, "list1")
                    else:
                        segs_dict = change_keyword(k, v, segs_dict, "list2")
        if operation_mode == "delete":
            delete_keywords, _ = match_keyword(operation_map["delete"], segs_dict)
            segs_dict = {k: v for k, v in segs_dict.items() if k not in delete_keywords}
    return segs_dict


def simplify_inp(segs_dict, length=10):
    """
    简化inp文件，便于用户决定后续如何修改
    :param segs_dict: 源自chunk的list
    :param length:关键字段保留长度
    :return:list
    """
    merge_list = []
    for element in segs_dict.values():
        merge_list.extend(element[:length])
    return merge_list


def save(content_list, root, name, target_dir):
    target_folder_path = os.path.join(root, target_dir)
    os.makedirs(target_folder_path, exist_ok=True)
    new_file_path = os.path.join(target_folder_path, name + '.inp')
    with open(new_file_path, 'w') as file:
        file.write("\n".join(content_list))
    print(f"已保存至文件夹{target_dir}-文件名{name}")


file_paths = find_inp_files(root, target_dir[0])
