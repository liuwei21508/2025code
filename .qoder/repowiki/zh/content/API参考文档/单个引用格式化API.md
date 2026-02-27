# 单个引用格式化API

<cite>
**本文档引用的文件**
- [app.py](file://app.py)
- [run.py](file://run.py)
- [requirements.txt](file://requirements.txt)
- [README.md](file://README.md)
- [templates/index.html](file://templates/index.html)
- [test_formatter.py](file://test_formatter.py)
- [test_final_format.py](file://test_final_format.py)
- [test_journal_conversion.py](file://test_journal_conversion.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构概览](#架构概览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文档详细说明了POST /format端点的API规范，该API用于格式化单个文献引用。该服务基于Flask框架构建，提供了完整的文献引用格式化功能，包括作者标注系统（通讯作者*和共同第一作者#）、期刊名称转换、以及Word文档导出功能。

## 项目结构
该项目采用Flask Web应用的标准结构，主要包含以下组件：

```mermaid
graph TB
subgraph "Web应用结构"
A[app.py - 主应用] --> B[templates/ - HTML模板]
A --> C[static/ - 静态资源]
A --> D[测试文件]
E[run.py - 启动脚本] --> A
F[requirements.txt - 依赖管理] --> A
end
subgraph "前端界面"
B --> G[index.html - 主页面]
B --> H[base.html - 基础模板]
end
subgraph "测试套件"
D --> I[test_formatter.py]
D --> J[test_final_format.py]
D --> K[test_journal_conversion.py]
end
```

**图表来源**
- [app.py](file://app.py#L1-L428)
- [run.py](file://run.py#L1-L10)

**章节来源**
- [app.py](file://app.py#L1-L428)
- [run.py](file://run.py#L1-L10)
- [requirements.txt](file://requirements.txt#L1-L1)

## 核心组件
POST /format端点是本项目的核心API，负责接收文献引用数据并返回格式化结果。该端点实现了以下关键功能：

### API端点定义
- **端点**: `/format`
- **方法**: `POST`
- **内容类型**: `application/json`
- **功能**: 格式化单个文献引用，包括作者标注和期刊名称转换

### 请求参数规范
| 参数名称 | 类型 | 必需 | 描述 | 示例 |
|---------|------|------|------|------|
| citation | string | 是 | 原始文献引用文本 | "Smith A, Johnson B. Advanced research techniques. Nature. 2025 Jan 1;37(5):123-130." |
| corresponding_authors | array[string] | 否 | 通讯作者姓名列表 | ["Johnson B", "Smith A"] |
| co_first_authors | array[string] | 否 | 共同第一作者姓名列表 | ["Smith A", "Johnson B"] |

### 响应格式
API返回JSON格式的响应，包含格式化后的文献引用：

```json
{
  "formatted_citation": "Smith A*, Johnson B#, Advanced research techniques. <strong><em>Nature</em></strong>. 2025 Jan 1;37(5):123-130."
}
```

**章节来源**
- [app.py](file://app.py#L365-L374)
- [test_formatter.py](file://test_formatter.py#L10-L14)

## 架构概览
该API采用简洁的三层架构设计：

```mermaid
sequenceDiagram
participant Client as 客户端
participant Flask as Flask应用
participant Formatter as 格式化器
participant JournalDB as 期刊数据库
Client->>Flask : POST /format (JSON数据)
Flask->>Formatter : 解析请求参数
Formatter->>Formatter : 清理输入文本
Formatter->>Formatter : 解析作者列表
Formatter->>Formatter : 应用作者标注规则
Formatter->>JournalDB : 查找期刊全称
JournalDB-->>Formatter : 返回期刊全称
Formatter->>Formatter : 转换期刊名称格式
Formatter->>Formatter : 移除DOI/PMID信息
Formatter-->>Flask : 返回格式化结果
Flask-->>Client : JSON响应
```

**图表来源**
- [app.py](file://app.py#L164-L276)
- [app.py](file://app.py#L365-L374)

## 详细组件分析

### 1. 格式化核心算法
格式化函数实现了复杂的文本处理逻辑：

```mermaid
flowchart TD
Start([开始格式化]) --> Clean["清理输入文本<br/>去除首尾空白"]
Clean --> Parse["解析作者部分<br/>提取作者列表"]
Parse --> CheckDate{"检查日期模式"}
CheckDate --> |找到日期| ExtractJournal["提取期刊名称<br/>基于位置判断"]
CheckDate --> |未找到日期| ScanParts["扫描各部分<br/>寻找期刊缩写"]
ExtractJournal --> ApplyFormat["应用格式化规则"]
ScanParts --> ApplyFormat
ApplyFormat --> MarkAuthors["标记作者身份<br/>通讯作者* 和 共同第一作者#"]
MarkAuthors --> RemoveExtra["移除额外信息<br/>DOI/PMID/PMCID"]
RemoveExtra --> Combine["重新组合引用"]
Combine --> End([返回结果])
```

**图表来源**
- [app.py](file://app.py#L164-L276)

### 2. 作者标注系统
作者标注系统支持两种特殊的作者标识：

#### 通讯作者标记规则
- **标记符号**: `*`
- **应用场景**: 标识通讯作者
- **实现逻辑**: 在通讯作者姓名后添加星号
- **示例**: `"Smith A"` → `"Smith A*"`

#### 共同第一作者标记规则
- **标记符号**: `#`
- **应用场景**: 标识共同第一作者
- **实现逻辑**: 在共同第一作者姓名后添加井号
- **示例**: `"Johnson B"` → `"Johnson B#"`

#### 标记优先级规则
当作者同时满足两种条件时，标记顺序为：
1. 先应用通讯作者标记 (`*`)
2. 再应用共同第一作者标记 (`#`)

**章节来源**
- [app.py](file://app.py#L194-L211)
- [test_final_format.py](file://test_final_format.py#L32-L34)

### 3. 期刊名称转换机制
系统内置了全面的期刊名称映射数据库，支持以下功能：

#### 期刊映射策略
- **最长匹配优先**: 按期刊名称长度降序排列，优先匹配更长的名称
- **单词边界匹配**: 使用正则表达式确保精确的单词边界匹配
- **HTML格式化**: 将完整期刊名称转换为加粗斜体格式

#### 支持的期刊范围
系统支持超过160种主流期刊的缩写转换，包括但不限于：
- Nature系列期刊
- Science系列期刊  
- Cell系列期刊
- 顶级生物信息学期刊
- 顶级医学期刊

**章节来源**
- [app.py](file://app.py#L9-L162)
- [app.py](file://app.py#L222-L255)

### 4. 错误处理机制
API实现了多层次的错误处理：

#### 输入验证
- **空输入处理**: 自动清理输入文本的首尾空白
- **格式验证**: 检查引用文本的基本格式
- **作者列表验证**: 确保作者列表的有效性

#### 异常处理流程
```mermaid
flowchart TD
Request[接收请求] --> Validate{验证输入}
Validate --> |有效| Process[处理请求]
Validate --> |无效| ReturnError[返回错误]
Process --> Success[格式化成功]
Process --> Failure[格式化失败]
Success --> ReturnSuccess[返回成功响应]
Failure --> ReturnError
ReturnError --> End[结束]
ReturnSuccess --> End
```

**图表来源**
- [app.py](file://app.py#L365-L374)

**章节来源**
- [app.py](file://app.py#L182-L189)
- [app.py](file://app.py#L365-L374)

## 依赖关系分析

### 外部依赖
项目使用Flask作为Web框架，版本为2.3.2，提供了RESTful API开发所需的所有功能。

### 内部模块依赖
```mermaid
graph LR
A[app.py] --> B[format_citation 函数]
A --> C[format_citation_route 端点]
A --> D[generate_word_document 导出函数]
B --> E[JOURNAL_FULL_NAMES 期刊映射]
C --> B
D --> F[HTML模板生成]
```

**图表来源**
- [app.py](file://app.py#L1-L428)

**章节来源**
- [requirements.txt](file://requirements.txt#L1-L1)
- [app.py](file://app.py#L1-L428)

## 性能考虑
考虑到API的轻量级特性，性能优化主要集中在以下方面：

### 文本处理优化
- **正则表达式缓存**: 期刊名称匹配使用预编译的正则表达式
- **最短匹配优先**: 通过优化的匹配算法减少不必要的计算
- **内存管理**: 及时释放中间变量，避免内存泄漏

### 并发处理
- **单线程模型**: Flask默认的开发服务器采用单线程模型
- **生产环境建议**: 生产部署建议使用WSGI服务器如Gunicorn

## 故障排除指南

### 常见问题及解决方案

#### 1. API调用失败
**症状**: HTTP状态码非200
**可能原因**:
- 网络连接问题
- 服务器未启动
- 端口被占用

**解决步骤**:
1. 确认服务器正在运行
2. 检查端口5000是否可用
3. 验证网络连接

#### 2. 格式化结果异常
**症状**: 作者标注不正确或期刊名称未转换
**可能原因**:
- 作者姓名不匹配（大小写敏感）
- 期刊缩写不在支持列表中
- 输入格式不符合预期

**解决步骤**:
1. 检查作者姓名的拼写和格式
2. 确认期刊缩写在支持列表中
3. 验证输入文本的完整性

#### 3. 服务器启动问题
**症状**: 无法启动Flask应用
**可能原因**:
- Python环境问题
- 依赖包缺失
- 权限问题

**解决步骤**:
1. 检查Python版本兼容性
2. 安装所有依赖包
3. 确认文件权限

**章节来源**
- [run.py](file://run.py#L1-L10)
- [requirements.txt](file://requirements.txt#L1-L1)

## 结论
POST /format端点提供了一个功能完整、易于使用的文献引用格式化服务。其核心优势包括：

1. **精确的作者标注**: 支持通讯作者和共同第一作者的双重标注系统
2. **智能期刊识别**: 内置全面的期刊名称映射数据库
3. **灵活的格式化**: 支持多种引用格式和自定义需求
4. **用户友好**: 提供完整的前端界面和Word文档导出功能

该API适合学术机构、研究团队和个人研究人员使用，能够显著提高文献管理的效率和准确性。

## 附录

### 完整请求示例
```json
{
  "citation": "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918.",
  "corresponding_authors": ["Liu W", "Wang D"],
  "co_first_authors": ["Tian R", "Xue Z"]
}
```

### 完整响应示例
```json
{
  "formatted_citation": "Tian R#, Xue Z#, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D*, Ye Y, Liu W*. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. <strong><em>Nature Communications</em></strong>. 2025 Oct 6;16(1):8855."
}
```

### 客户端集成最佳实践

#### 1. 前端集成
- 使用AJAX异步调用API
- 实现错误处理和用户反馈
- 支持批量处理和单个处理

#### 2. 后端集成
- 设置适当的超时时间
- 实现重试机制
- 缓存常用期刊名称

#### 3. 数据验证
- 验证作者姓名的格式
- 检查输入数据的完整性
- 处理特殊字符和编码问题

**章节来源**
- [test_formatter.py](file://test_formatter.py#L5-L19)
- [test_final_format.py](file://test_final_format.py#L15-L22)
- [templates/index.html](file://templates/index.html#L88-L113)