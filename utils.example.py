# 根目录地址
root = "C:\\Users\\yingzongyuan\\Desktop\\python"
# 提取主从节点的关键词 需为单个str的list, 与base中的rigid_node段同时存在
edit_keyword = ["*ELEMENT, TYPE=CONN3D2"]
# 提取主从节点，可采用的模式
mode_list = ["*EQUATION", "*ELEMENT, TYPE=CONN3D2, ELSET"]
# 文件夹
# 0：原始inp；1：简化后保存；2：修改后保存
target_dir = ["ntop", "simplify", "modify"]
# 可接受的相似度得分，高于此值才可通过，否则报错
set_score = 80

# 除去主从节点外，其他占位符，信息输入
# 一般用于多组数据，如生成不同施力
# 键为inp文件名（表现为原文件名_键），值为替换的值
other_placeholder = {
    # "00": 22,
    # "11":33
}

# 基础map
base_map = {
    "add": {
        "*NSET, NSET=CID1": {
            "*NSET, NSET=RIGID_NODE": [
                "*NSET, NSET=RIGID_NODE", "_NODES_", "*Surface=_TEST_, type=NODE", "name=RIGID_SURFACE", "RIGID_NODE"
            ]
        },
        "*ELEMENT, TYPE=C3D4, ELSET=PID1": {
            "*NSET, NSET=REF_NODE": ["*NSET, NSET=REF_NODE"]
        }

    },
    "modify": {
        "ELEMENT, TYPE=CONN3D2, ELSET=PID1_ID155295": [
            "*COUPLING, CONSTRAINT NAME=Rigid_Mass_Connection, REF NODE=_REF_NODE_, SURFACE=RIGID_SURFACE",
            "*KINEMATIC",
            "1,6"
        ],
        "*STATIC": ["0.1, 1.0, 1e-05, 1.0"],
    },
    "delete": [
        "TRANSFORM, NSET=CID1, TYPE=R",
        "TRANSFORM, NSET=CID2, TYPE=R",
        "ELSET, ELSET=element set",
        "NSET, NSET=CID2"
    ]
}
# return base_operation_map


"""参考"""
# operation_map = {
#     "add": {
#         "head": {
#             "*test": [
#                 "ab"
#             ],
#         },
#     },
#     "modify": {
#         "nall": ["*ee", 'ccc'],
#     },
#
#     "delete": [
#         "*CLOAD,",
#     ],
# }
