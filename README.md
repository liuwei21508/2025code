# 文献引用格式化工具

这是一个基于Web的文献引用格式化工具，可以根据指定的格式要求自动格式化文献引用。

## 功能特性

1. 单个文献引用格式化
2. 批量文献引用格式化
3. 自动识别和格式化通讯作者（加粗并标记*）
4. 自动识别和标记共同第一作者（标记#）
5. 自动将期刊缩写转换为期刊全称
6. 期刊名称自动加粗斜体显示

## 格式要求

- 字号：5号
- 中文字体：宋体
- 英文字体：Times New Roman
- 通讯作者：加粗并标记*
- 共同第一作者：标记#
- 期刊名称：全称，加粗斜体

## 安装和运行

1. 安装依赖：
   ```
   pip install -r requirements.txt
   ```

2. 运行应用：
   ```
   python run.py
   ```

3. 在浏览器中访问 `http://localhost:5000`

## 使用方法

1. 在文本框中输入原始文献引用
2. 输入通讯作者和共同第一作者（用逗号分隔）
3. 点击"格式化"按钮
4. 查看格式化结果并复制到剪贴板

## 批量处理

1. 在批量处理区域的文本框中输入多条文献引用（每行一条）
2. 输入通讯作者和共同第一作者
3. 点击"批量格式化"按钮
4. 查看所有格式化结果并复制到剪贴板

## 支持的期刊

目前支持以下期刊的缩写到全称的转换：
- Nat Commun → Nature Communications
- Cell → Cell
- Science → Science
- Nature → Nature
- Proc Natl Acad Sci U S A → Proceedings of the National Academy of Sciences of the United States of America
- Nucleic Acids Res → Nucleic Acids Research
- Genome Biol → Genome Biology
- Genome Res → Genome Research
- Bioinformatics → Bioinformatics
- Brief Bioinform → Briefings in Bioinformatics
- PLoS Comput Biol → PLOS Computational Biology
- BMC Bioinformatics → BMC Bioinformatics
- Nat Biotechnol → Nature Biotechnology
- Cell Syst → Cell Systems
- Mol Syst Biol → Molecular Systems Biology
- J Comput Biol → Journal of Computational Biology
- BMC Genomics → BMC Genomics
- Hum Mol Genet → Human Molecular Genetics
- Genetics → Genetics
- Genome Med → Genome Medicine

## 扩展支持

如需添加更多期刊支持，请修改 `app.py` 文件中的 `JOURNAL_FULL_NAMES` 字典。