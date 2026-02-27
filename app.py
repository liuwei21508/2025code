from flask import Flask, render_template, request, jsonify, Response
import re
import io
import base64

app = Flask(__name__)

# 期刊全称映射
JOURNAL_FULL_NAMES = {
    "Nat Commun": "Nature Communications",
    "Cell": "Cell",
    "Science": "Science",
    "Nature": "Nature",
    "Proc Natl Acad Sci U S A": "Proceedings of the National Academy of Sciences of the United States of America",
    "Nucleic Acids Res": "Nucleic Acids Research",
    "Genome Biol": "Genome Biology",
    "Genome Res": "Genome Research",
    "Bioinformatics": "Bioinformatics",
    "Brief Bioinform": "Briefings in Bioinformatics",
    "PLoS Comput Biol": "PLOS Computational Biology",
    "BMC Bioinformatics": "BMC Bioinformatics",
    "Nat Biotechnol": "Nature Biotechnology",
    "Cell Syst": "Cell Systems",
    "Mol Syst Biol": "Molecular Systems Biology",
    "J Comput Biol": "Journal of Computational Biology",
    "BMC Genomics": "BMC Genomics",
    "Hum Mol Genet": "Human Molecular Genetics",
    "Genetics": "Genetics",
    "Genome Med": "Genome Medicine",
    "Neuropharmacology": "Neuropharmacology",
    "ACS Sens": "ACS Sensors",
    "Life Sci": "Life Sciences",
    "Br Med J": "British Medical Journal",
    "J Am Med Assoc": "Journal of the American Medical Association",
    "Lancet": "Lancet",
    "N Engl J Med": "New England Journal of Medicine",
    "Cancer Cell": "Cancer Cell",
    "Cell Host Microbe": "Cell Host & Microbe",
    "Cell Metab": "Cell Metabolism",
    "Cell Res": "Cell Research",
    "Cell Stem Cell": "Cell Stem Cell",
    "Dev Cell": "Developmental Cell",
    "Immunity": "Immunity",
    "Lancet Infect Dis": "Lancet Infectious Diseases",
    "Mol Cell": "Molecular Cell",
    "Nat Biomed Eng": "Nature Biomedical Engineering",
    "Nat Catal": "Nature Catalysis",
    "Nat Cell Biol": "Nature Cell Biology",
    "Nat Chem Biol": "Nature Chemical Biology",
    "Nat Chem": "Nature Chemistry",
    "Nat Clim Chang": "Nature Climate Change",
    "Nat Ecol Evol": "Nature Ecology & Evolution",
    "Nat Electron": "Nature Electronics",
    "Nat Genet": "Nature Genetics",
    "Nat Geosci": "Nature Geoscience",
    "Nat Hum Behav": "Nature Human Behaviour",
    "Nat Immunol": "Nature Immunology",
    "Nat Mater": "Nature Materials",
    "Nat Med": "Nature Medicine",
    "Nat Methods": "Nature Methods",
    "Nat Microbiol": "Nature Microbiology",
    "Nat Nanotechnol": "Nature Nanotechnology",
    "Nat Neurosci": "Nature Neuroscience",
    "Nat Phys": "Nature Physics",
    "Nat Struct Mol Biol": "Nature Structural & Molecular Biology",
    "Nat Sustain": "Nature Sustainability",
    "Neuron": "Neuron",
    "Sci Immunol": "Science Immunology",
    "Sci Transl Med": "Science Translational Medicine",
    "Am J Respir Crit Care Med": "American Journal of Respiratory and Critical Care Medicine",
    "Blood": "Blood",
    "Cancer Discov": "Cancer Discovery",
    "Cell Rep": "Cell Reports",
    "J Am Chem Soc": "Journal of the American Chemical Society",
    "Kidney Int": "Kidney International",
    "Mol Psychiatry": "Molecular Psychiatry",
    "Nat Aging": "Nature Aging",
    "Nat Cancer": "Nature Cancer",
    "Nat Cardiovasc Res": "Nature Cardiovascular Research",
    "Nat Chem Eng": "Nature Chemical Engineering",
    "Nat Comput Sci": "Nature Computational Science",
    "Nat Mach Intell": "Nature Machine Intelligence",
    "Nat Metab": "Nature Metabolism",
    "Nat Synth": "Nature Synthesis",
    "Sci Adv": "Science Advances",
    "ACS Catal": "ACS Catalysis",
    "ACS Nano": "ACS Nano",
    "Acta Pharm Sin B": "Acta Pharmaceutica Sinica B",
    "Acta Pharmacol Sin": "Acta Pharmacologica Sinica",
    "Adv Mater": "Advanced Materials",
    "Adv Sci": "Advanced Science",
    "Aging Cell": "Aging Cell",
    "Am J Hum Genet": "American Journal of Human Genetics",
    "Angew Chem Int Ed": "Angewandte Chemie-International Edition",
    "Ann Neurol": "Annals of Neurology",
    "Ann Rheum Dis": "Annals of the Rheumatic Diseases",
    "Arthritis Rheumatol": "Arthritis & Rheumatology",
    "Autophagy": "Autophagy",
    "Biomaterials": "Biomaterials",
    "Bioresour Technol": "Bioresource Technology",
    "Brain": "Brain",
    "Br J Pharmacol": "British Journal of Pharmacology",
    "Cancer Immunol Res": "Cancer Immunology Research",
    "Cancer Res": "Cancer Research",
    "Cell Chem Biol": "Cell Chemical Biology",
    "Cell Death Differ": "Cell Death and Differentiation",
    "Cell Discov": "Cell Discovery",
    "Cell Genom": "Cell Genomics",
    "Cell Rep Med": "Cell Reports Medicine",
    "Cell Mol Immunol": "Cellular & Molecular Immunology",
    "Circ Res": "Circulation Research",
    "Clin Cancer Res": "Clinical Cancer Research",
    "Clin Infect Dis": "Clinical Infectious Diseases",
    "Comput Biol Med": "Computers in Biology and Medicine",
    "Development": "Development",
    "Diabetes": "Diabetes",
    "Diabetologia": "Diabetologia",
    "EBioMedicine": "EBioMedicine",
    "Elife": "eLife",
    "EMBO Mol Med": "EMBO Molecular Medicine",
    "EMBO Rep": "EMBO Reports",
    "Emerg Infect Dis": "Emerging Infectious Diseases",
    "Eur Heart J": "European Heart Journal",
    "Eur Respir J": "European Respiratory Journal",
    "Gut Microbes": "Gut microbes",
    "Haematologica": "Haematologica",
    "Hepatology": "Hepatology",
    "J Allergy Clin Immunol": "Journal of Allergy and Clinical Immunology",
    "J Autoimmun": "Journal of Autoimmunity",
    "J Control Release": "Journal of Controlled Release",
    "J Hematol Oncol": "Journal of Hematology & Oncology",
    "J Hepatol": "Journal of Hepatology",
    "J Pathol": "Journal of Pathology",
    "J Am Soc Nephrol": "Journal of the American Society of Nephrology",
    "J Thromb Haemost": "Journal of Thrombosis and Haemostasis",
    "J Am Coll Cardiol": "Journal of the American College of Cardiology",
    "Leukemia": "Leukemia",
    "mBio": "mBio",
    "Metab Eng": "Metabolic Engineering",
    "Microbiome": "Microbiome",
    "Mod Pathol": "Modern Pathology",
    "Mol Biol Evol": "Molecular Biology and Evolution",
    "Mol Cancer": "Molecular Cancer",
    "Mol Ther": "Molecular Therapy",
    "Nano Lett": "Nano Letters",
    "Natl Sci Rev": "National Science Review",
    "NPJ Regen Med": "npj Regenerative Medicine",
    "NPJ Vaccines": "npj Vaccines",
    "Oncogene": "Oncogene",
    "Pain": "Pain",
    "Pharmacol Res": "Pharmacological Research",
    "PLoS Biol": "PLoS Biology",
    "PLoS Med": "PLoS Medicine",
    "PLoS Pathog": "PLoS Pathogens",
    "Prog Neurobiol": "Progress in Neurobiology",
    "Protein Cell": "Protein & Cell",
    "Redox Biol": "Redox Biology",
    "Sci Bull": "Science Bulletin",
    "Sci Signal": "Science Signaling",
    "Sci China Life Sci": "Science China-Life Sciences",
    "Signal Transduct Target Ther": "Signal Transduction and Targeted Therapy"
}

def format_citation(citation_text, corresponding_authors=None, co_first_authors=None):
    """
    格式化文献引用
    
    参数:
    citation_text: 原始文献引用文本
    corresponding_authors: 通讯作者列表
    co_first_authors: 共同第一作者列表
    
    返回:
    格式化后的文献引用
    """
    # 默认值处理
    if corresponding_authors is None:
        corresponding_authors = []
    if co_first_authors is None:
        co_first_authors = []
    
    # 清理输入文本
    citation_text = citation_text.strip()
    
    # 使用正则表达式解析引用文本
    # 匹配作者部分（直到第一个句点）
    author_match = re.match(r'^([^\.]+)\.', citation_text)
    if not author_match:
        return citation_text  # 如果无法解析，返回原文本
    
    authors_part = author_match.group(1).strip()
    remaining_text = citation_text[len(authors_part) + 1:].strip()  # 剩余部分
    
    # 处理作者部分
    authors = [author.strip() for author in authors_part.split(',') if author.strip()]
    
    # 格式化作者
    formatted_authors = []
    for i, author in enumerate(authors):
        formatted_author = author
        
        # 检查是否为共同第一作者
        if author in co_first_authors:
            formatted_author += "#"
        
        # 检查是否为通讯作者
        if author in corresponding_authors:
            formatted_author = f"{formatted_author}*"
        
        formatted_authors.append(formatted_author)
    
    # 重新组合作者部分
    formatted_authors_str = ', '.join(formatted_authors)
    
    # 处理期刊部分，获取期刊全称
    # 分割剩余文本
    parts = remaining_text.split('. ')
    if len(parts) >= 1:
        # 在所有部分中查找匹配的期刊缩写
        formatted_parts = parts[:]
        # 按照最长匹配优先的原则排序
        sorted_journals = sorted(JOURNAL_FULL_NAMES.items(), key=lambda x: len(x[0]), reverse=True)
        
        # 改进的期刊识别逻辑：
        # 期刊名称通常在日期之前，且不包含数字和特殊字符
        # 我们会检查每个部分是否可能是期刊名称
        for i, part in enumerate(parts):
            # 检查是否包含日期模式（年份）
            if re.search(r'\b(19|20)\d{2}\b', part):
                # 如果包含年份，前面的部分可能是期刊名称
                if i > 0:
                    # 检查前一个部分是否为已知期刊
                    journal_part = parts[i-1]
                    for abbr, full_name in sorted_journals:
                        # 使用正则表达式精确匹配期刊缩写（确保它是单词边界）
                        pattern = r'\b' + re.escape(abbr) + r'\b'
                        if re.search(pattern, journal_part):
                            # 将期刊名设置为加粗斜体并替换
                            formatted_journal_name = f"<strong><em>{full_name}</em></strong>"
                            formatted_parts[i-1] = re.sub(pattern, formatted_journal_name, journal_part, 1)
                            break
                break  # 找到日期后停止搜索
        
        # 如果没有找到日期模式，使用原来的逻辑
        if formatted_parts == parts[:]:
            # 遍历每个部分，查找期刊缩写
            for i, part in enumerate(parts):
                for abbr, full_name in sorted_journals:
                    # 使用正则表达式精确匹配期刊缩写（确保它是单词边界）
                    pattern = r'\b' + re.escape(abbr) + r'\b'
                    if re.search(pattern, part):
                        # 将期刊名设置为加粗斜体并替换
                        formatted_journal_name = f"<strong><em>{full_name}</em></strong>"
                        formatted_parts[i] = re.sub(pattern, formatted_journal_name, part, 1)
                        break  # 找到匹配后跳出内层循环
        
        # 重构部分，去除DOI、PMID和PMCID部分
        # 找到最后一个有效的部分（通常是期刊信息和页码）
        last_valid_index = len(formatted_parts) - 1
        for i, part in enumerate(formatted_parts):
            if re.match(r'doi:|PMID:|PMCID:', part):
                last_valid_index = i - 1
                break
        
        # 只保留到有效部分
        if last_valid_index >= 0:
            formatted_parts = formatted_parts[:last_valid_index + 1]
        
        formatted_remaining_text = '. '.join(formatted_parts)
    else:
        formatted_remaining_text = remaining_text
    
    # 组合最终结果
    formatted_citation = f"{formatted_authors_str}. {formatted_remaining_text}"
    
    return formatted_citation

def generate_word_document(content, is_batch=False):
    """生成符合格式要求的Word文档内容"""
    # 创建带有格式的Word文档内容
    if is_batch:
        # 批量处理的Word文档格式
        word_content = f"""<!DOCTYPE html>
<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word" xmlns="http://www.w3.org/TR/REC-html40">
<head>
    <meta charset="UTF-8">
    <title>批量文献引用格式化结果</title>
    <!--[if gte mso 9]><xml>
    <w:WordDocument>
        <w:View>Print</w:View>
        <w:Zoom>100</w:Zoom>
        <w:DoNotOptimizeForBrowser/>
    </w:WordDocument>
    </xml><![endif]-->
    <style>
        body {{
            font-family: 'Times New Roman', 'SimSun', serif;
            font-size: 10.5pt; /* 5号字体 */
        }}
        .citation {{
            font-family: 'Times New Roman', 'SimSun', serif;
            font-size: 10.5pt;
            line-height: 1.5;
            margin-bottom: 15pt;
        }}
        strong {{
            font-weight: bold;
        }}
        em {{
            font-style: italic;
        }}
    </style>
</head>
<body>
    <h2>批量文献引用格式化结果</h2>
    <div class="citation">{content}</div>
</body>
</html>"""
    else:
        # 单个处理的Word文档格式
        word_content = f"""<!DOCTYPE html>
<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word" xmlns="http://www.w3.org/TR/REC-html40">
<head>
    <meta charset="UTF-8">
    <title>文献引用格式化结果</title>
    <!--[if gte mso 9]><xml>
    <w:WordDocument>
        <w:View>Print</w:View>
        <w:Zoom>100</w:Zoom>
        <w:DoNotOptimizeForBrowser/>
    </w:WordDocument>
    </xml><![endif]-->
    <style>
        body {{
            font-family: 'Times New Roman', 'SimSun', serif;
            font-size: 10.5pt; /* 5号字体 */
        }}
        .citation {{
            font-family: 'Times New Roman', 'SimSun', serif;
            font-size: 10.5pt;
            line-height: 1.5;
        }}
        strong {{
            font-weight: bold;
        }}
        em {{
            font-style: italic;
        }}
    </style>
</head>
<body>
    <h2>文献引用格式化结果</h2>
    <div class="citation">{content}</div>
</body>
</html>"""
    
    return word_content

@app.route('/')
def index():
    # 提供示例引用
    sample_citation = "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918."
    return render_template('index.html', sample_citation=sample_citation)

@app.route('/format', methods=['POST'])
def format_citation_route():
    data = request.json
    citation_text = data.get('citation', '')
    corresponding_authors = data.get('corresponding_authors', [])
    co_first_authors = data.get('co_first_authors', [])
    
    formatted = format_citation(citation_text, corresponding_authors, co_first_authors)
    
    return jsonify({'formatted_citation': formatted})

# 批量处理端点
@app.route('/batch_format', methods=['POST'])
def batch_format_citations():
    data = request.json
    citations = data.get('citations', [])
    corresponding_authors = data.get('corresponding_authors', [])
    co_first_authors = data.get('co_first_authors', [])
    
    formatted_citations = []
    for i, citation in enumerate(citations):
        formatted = format_citation(citation, corresponding_authors, co_first_authors)
        formatted_citations.append(f"[{i+1}] {formatted}")
    
    return jsonify({'formatted_citations': formatted_citations})

# 导出到Word端点（单个）
@app.route('/export_word', methods=['POST'])
def export_to_word():
    data = request.json
    content = data.get('content', '')
    
    # 生成Word文档内容
    word_content = generate_word_document(content, is_batch=False)
    
    # 返回Word文档
    return Response(
        word_content,
        mimetype='application/msword',
        headers={
            'Content-Disposition': 'attachment; filename=citation_formatted.doc'
        }
    )

# 导出到Word端点（批量）
@app.route('/export_batch_word', methods=['POST'])
def export_batch_to_word():
    data = request.json
    content = data.get('content', '')
    
    # 生成Word文档内容
    word_content = generate_word_document(content, is_batch=True)
    
    # 返回Word文档
    return Response(
        word_content,
        mimetype='application/msword',
        headers={
            'Content-Disposition': 'attachment; filename=batch_citations_formatted.doc'
        }
    )

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)