## 适用于Abaqus INP文件的批处理程序

#### 功能

- 简化INP文件
- 查看关键词 (生成keywords_inps.csv)
- 模糊匹配关键词
  - 删除
  - 添加
  - 编辑
    - 仅关键词行
    - 去除关键词行的内容块
    - 整体段落

- 支持提取inp中内容后编辑写入

#### 说明

- MainPY：主程序

  - anaylze
  - simplify
  - modify

- ModifyFunc：modify使用到的函数放置位置

- OperationMap：处理映射关系

- EditMode：编辑inp模式的函数，只和OperationMap某些函数交互

- untils：设置

- CSVandLogging：记录

- keywords_inps.csv,match_keyword.log：过程文件

  

