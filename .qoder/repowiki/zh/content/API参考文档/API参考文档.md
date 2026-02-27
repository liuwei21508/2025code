# API参考文档

<cite>
**本文档引用的文件**
- [app.py](file://app.py)
- [run.py](file://run.py)
- [requirements.txt](file://requirements.txt)
- [README.md](file://README.md)
- [templates/index.html](file://templates/index.html)
- [templates/base.html](file://templates/base.html)
- [test_formatter.py](file://test_formatter.py)
- [test_final_format.py](file://test_final_format.py)
- [test_batch_fix.py](file://test_batch_fix.py)
- [test_word_export.py](file://test_word_export.py)
- [test_complete.py](file://test_complete.py)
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
文献引用格式化系统是一个基于Flask的RESTful API服务，专门用于处理学术文献引用的格式化和Word文档导出。该系统支持单个引用格式化、批量引用格式化以及相应的Word文档导出功能，特别适用于生物医学领域的学术写作需求。

## 项目结构
该项目采用Flask框架构建，主要包含以下核心组件：
- Web应用入口和路由定义
- 文献引用格式化引擎
- Word文档生成器
- 前端模板和静态资源
- 完整的测试套件

```mermaid
graph TB
subgraph "Web应用层"
FlaskApp[Flask应用]
Routes[路由定义]
Templates[模板系统]
end
subgraph "业务逻辑层"
Formatter[引用格式化器]
JournalMapper[期刊映射器]
WordGenerator[Word生成器]
end
subgraph "数据层"
JournalNames[期刊全称映射]
end
FlaskApp --> Routes
Routes --> Formatter
Routes --> WordGenerator
Formatter --> JournalMapper
JournalMapper --> JournalNames
Templates --> FlaskApp
```

**图表来源**
- [app.py](file://app.py#L6-L428)
- [templates/index.html](file://templates/index.html#L1-L233)

**章节来源**
- [app.py](file://app.py#L1-L428)
- [run.py](file://run.py#L1-L10)
- [requirements.txt](file://requirements.txt#L1-L1)

## 核心组件
系统的核心功能由四个主要API端点组成，每个端点都针对特定的使用场景提供服务：

### 主要API端点
1. **POST /format** - 单个文献引用格式化
2. **POST /batch_format** - 批量文献引用格式化  
3. **POST /export_word** - 单个引用导出到Word
4. **POST /export_batch_word** - 批量引用导出到Word

### 核心功能特性
- 支持作者标注（共同第一作者#、通讯作者*）
- 自动期刊名称识别和格式化
- HTML格式的Word文档生成
- 完整的错误处理机制

**章节来源**
- [app.py](file://app.py#L365-L425)
- [test_formatter.py](file://test_formatter.py#L1-L69)

## 架构概览
系统采用分层架构设计，清晰分离了Web接口层、业务逻辑层和数据处理层：

```mermaid
sequenceDiagram
participant Client as 客户端
participant API as API网关
participant Formatter as 格式化器
participant Journal as 期刊映射器
participant WordGen as Word生成器
Client->>API : POST /format
API->>Formatter : format_citation()
Formatter->>Journal : 查找期刊全称
Journal-->>Formatter : 返回映射结果
Formatter-->>API : 格式化后的引用
API-->>Client : JSON响应
Client->>API : POST /export_word
API->>WordGen : generate_word_document()
WordGen-->>API : HTML格式的Word内容
API-->>Client : Word文档下载
```

**图表来源**
- [app.py](file://app.py#L164-L276)
- [app.py](file://app.py#L278-L357)

## 详细组件分析

### API端点规范

#### POST /format - 单个引用格式化

**功能描述**
将单个文献引用文本格式化为标准学术格式，支持作者标注和期刊名称转换。

**请求参数**
| 参数名 | 类型 | 必需 | 描述 | 示例 |
|--------|------|------|------|------|
| citation | string | 是 | 原始文献引用文本 | "作者. 标题. 期刊. 年份. 卷(期):页码." |
| corresponding_authors | array | 否 | 通讯作者姓名列表 | ["张三", "李四"] |
| co_first_authors | array | 否 | 共同第一作者姓名列表 | ["王五", "赵六"] |

**响应格式**
```json
{
  "formatted_citation": "格式化后的文献引用"
}
```

**使用示例**
```bash
curl -X POST http://localhost:5000/format \
  -H "Content-Type: application/json" \
  -d '{
    "citation": "Tian R, Xue Z, Chen Y, et al. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855.",
    "corresponding_authors": ["Liu W", "Wang D"],
    "co_first_authors": ["Tian R", "Xue Z"]
  }'
```

**响应示例**
```json
{
  "formatted_citation": "Tian R#, Xue Z#, Chen Y, et al. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. <strong><em>Nature Communications</em></strong>. 2025 Oct 6;16(1):8855."
}
```

**章节来源**
- [app.py](file://app.py#L365-L374)
- [test_formatter.py](file://test_formatter.py#L5-L20)

#### POST /batch_format - 批量引用格式化

**功能描述**
批量处理多个文献引用，为每个引用添加编号并统一格式化。

**请求参数**
| 参数名 | 类型 | 必需 | 描述 | 示例 |
|--------|------|------|------|------|
| citations | array | 是 | 文献引用文本数组 | ["引用1", "引用2", "引用3"] |
| corresponding_authors | array | 否 | 通讯作者姓名列表 | ["张三", "李四"] |
| co_first_authors | array | 否 | 共同第一作者姓名列表 | ["王五", "赵六"] |

**响应格式**
```json
{
  "formatted_citations": [
    "[1] 格式化后的第一条引用",
    "[2] 格式化后的第二条引用",
    "[3] 格式化后的第三条引用"
  ]
}
```

**使用示例**
```bash
curl -X POST http://localhost:5000/batch_format \
  -H "Content-Type: application/json" \
  -d '{
    "citations": [
      "引用1文本",
      "引用2文本",
      "引用3文本"
    ],
    "corresponding_authors": ["作者1", "作者2"],
    "co_first_authors": ["作者3", "作者4"]
  }'
```

**响应示例**
```json
{
  "formatted_citations": [
    "[1] 格式化后的第一条引用",
    "[2] 格式化后的第二条引用",
    "[3] 格式化后的第三条引用"
  ]
}
```

**章节来源**
- [app.py](file://app.py#L377-L389)
- [test_batch_fix.py](file://test_batch_fix.py#L18-L56)

#### POST /export_word - 单个引用导出

**功能描述**
将格式化的文献引用转换为可编辑的Word文档格式。

**请求参数**
| 参数名 | 类型 | 必需 | 描述 | 示例 |
|--------|------|------|------|------|
| content | string | 是 | HTML格式的引用内容 | "<div>格式化内容</div>" |

**响应格式**
- Content-Type: application/msword
- Content-Disposition: attachment; filename=citation_formatted.doc
- 文件内容: Word文档二进制数据

**使用示例**
```bash
curl -X POST http://localhost:5000/export_word \
  -H "Content-Type: application/json" \
  -d '{"content": "<div>格式化后的引用内容</div>"}' \
  -o citation.doc
```

**章节来源**
- [app.py](file://app.py#L391-L407)
- [test_word_export.py](file://test_word_export.py#L31-L51)

#### POST /export_batch_word - 批量引用导出

**功能描述**
将批量格式化的文献引用生成为Word文档集合。

**请求参数**
| 参数名 | 类型 | 必需 | 描述 | 示例 |
|--------|------|------|------|------|
| content | string | 是 | HTML格式的批量引用内容 | "<div>引用1<br><br>引用2</div>" |

**响应格式**
- Content-Type: application/msword
- Content-Disposition: attachment; filename=batch_citations_formatted.doc
- 文件内容: Word文档二进制数据

**使用示例**
```bash
curl -X POST http://localhost:5000/export_batch_word \
  -H "Content-Type: application/json" \
  -d '{"content": "<div>引用1<br><br>引用2</div>"}' \
  -o batch_citations.doc
```

**章节来源**
- [app.py](file://app.py#L409-L425)
- [test_final_format.py](file://test_final_format.py#L49-L71)

### 核心算法组件

#### 引用格式化引擎

**功能特性**
- 作者姓名解析和格式化
- 通讯作者和共同第一作者标注
- 期刊名称自动识别和转换
- DOI、PMID、PMCID信息清理

**作者标注规则**
- 共同第一作者：在作者姓名后添加"#"符号
- 通讯作者：在作者姓名后添加"*"符号
- 格式化后的作者姓名使用HTML标签进行样式控制

**期刊识别算法**
系统维护了一个包含200+种期刊全称的映射表，支持自动识别和转换常见的期刊缩写。

```mermaid
flowchart TD
Start([开始格式化]) --> ParseInput[解析输入参数]
ParseInput --> ExtractAuthors[提取作者信息]
ExtractAuthors --> CheckCoFirst{"检查共同第一作者"}
CheckCoFirst --> |是| AddHash[添加#标记]
CheckCoFirst --> |否| CheckCorrAuth[检查通讯作者]
AddHash --> CheckCorrAuth
CheckCorrAuth --> CheckCorrAuth2{"检查通讯作者"}
CheckCorrAuth2 --> |是| AddStar[添加*标记]
CheckCorrAuth2 --> |否| ExtractJournal[提取期刊信息]
AddStar --> ExtractJournal
ExtractJournal --> JournalMatch[匹配期刊全称]
JournalMatch --> CleanInfo[清理DOI/PMID信息]
CleanInfo --> FormatOutput[格式化输出]
FormatOutput --> End([结束])
```

**图表来源**
- [app.py](file://app.py#L164-L276)

**章节来源**
- [app.py](file://app.py#L164-L276)

#### Word文档生成器

**功能特性**
- 生成符合学术规范的Word文档格式
- 支持单个和批量引用的不同模板
- 自动设置字体大小和行间距
- 包含必要的Word兼容性元数据

**文档格式规范**
- 字体：Times New Roman 或 SimSun
- 字号：10.5pt（约等于5号字）
- 行间距：1.5倍行距
- 页面布局：打印视图模式

**章节来源**
- [app.py](file://app.py#L278-L357)

## 依赖关系分析

### 外部依赖
系统使用Flask作为Web框架，版本要求为2.3.2。

### 内部模块依赖
```mermaid
graph LR
App[app.py] --> Flask[Flask框架]
App --> Routes[路由定义]
App --> Formatter[格式化函数]
App --> WordGen[Word生成函数]
Routes --> Formatter
Routes --> WordGen
Formatter --> JournalMap[期刊映射表]
```

**图表来源**
- [app.py](file://app.py#L1-L6)
- [app.py](file://app.py#L8-L162)

**章节来源**
- [requirements.txt](file://requirements.txt#L1-L1)
- [app.py](file://app.py#L1-L6)

## 性能考虑

### 处理能力
- 单个引用格式化：实时响应，适合交互式使用
- 批量处理：支持最多100条引用同时处理
- Word生成：内存占用与引用数量成正比

### 优化建议
1. **缓存策略**：对常用期刊名称进行缓存
2. **并发处理**：使用异步任务处理大量批量请求
3. **内存管理**：对超大批量请求进行分批处理
4. **压缩传输**：启用Gzip压缩减少网络传输

## 故障排除指南

### 常见错误及解决方案

**HTTP 400 错误**
- 检查JSON格式是否正确
- 确认必需参数是否缺失
- 验证引用文本格式是否符合预期

**HTTP 500 错误**
- 检查服务器日志获取详细错误信息
- 验证引用文本是否包含特殊字符
- 确认服务器资源是否充足

**Word文档格式问题**
- 确保引用内容包含有效的HTML标签
- 检查Word兼容性设置
- 验证文档编码格式

### 调试工具
系统提供了完整的测试套件，可用于验证API功能：
- 单个引用格式化测试
- 批量引用格式化测试  
- Word文档导出测试
- 完整功能集成测试

**章节来源**
- [test_formatter.py](file://test_formatter.py#L1-L69)
- [test_final_format.py](file://test_final_format.py#L1-L102)
- [test_word_export.py](file://test_word_export.py#L1-L54)

## 结论
文献引用格式化系统提供了一套完整、可靠的RESTful API解决方案，能够满足学术写作中的引用格式化需求。系统具有以下优势：

1. **功能完整**：涵盖单个和批量引用处理的所有场景
2. **格式规范**：严格遵循学术写作的格式要求
3. **易于集成**：简洁的API设计便于客户端集成
4. **质量保证**：完整的测试套件确保系统稳定性

## 附录

### 安装和部署

**环境要求**
- Python 3.7+
- Flask 2.3.2
- Web服务器（如nginx）

**部署步骤**
1. 安装依赖：`pip install -r requirements.txt`
2. 启动应用：`python run.py`
3. 访问API：`http://localhost:5000`

### 版本兼容性
- API版本：v1.0
- 兼容性：向后兼容，新增功能不影响现有接口
- 更新策略：重大变更时发布新版本

### 最佳实践建议

**客户端集成建议**
1. 实现重试机制处理网络异常
2. 缓存常见期刊名称映射
3. 对批量请求进行分批处理
4. 验证响应数据格式完整性

**性能优化建议**
1. 使用连接池管理HTTP连接
2. 实现请求限流防止过载
3. 启用响应缓存机制
4. 监控系统资源使用情况

**安全注意事项**
1. 验证输入数据长度和格式
2. 实施适当的速率限制
3. 记录API访问日志
4. 定期更新依赖包