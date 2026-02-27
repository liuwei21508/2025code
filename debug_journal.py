import re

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
    "Genome Med": "Genome Medicine"
}

def debug_journal_matching():
    # 测试用例 - 模拟完整引用中的期刊部分
    journal_info = "Nat Commun. 2025 Oct 6;16(1):8855"
    print(f"期刊信息: {journal_info}")
    
    # 按照最长匹配优先的原则排序
    sorted_journals = sorted(JOURNAL_FULL_NAMES.items(), key=lambda x: len(x[0]), reverse=True)
    
    formatted_journal_info = journal_info
    for abbr, full_name in sorted_journals:
        print(f"检查缩写: '{abbr}' -> 全称: '{full_name}'")
        # 使用正则表达式精确匹配期刊缩写（确保它是单词边界）
        pattern = r'\b' + re.escape(abbr) + r'\b'
        print(f"  正则表达式模式: {pattern}")
        match = re.search(pattern, journal_info)
        if match:
            print(f"  ✓ 匹配成功!")
            print(f"  匹配位置: {match.span()}")
            print(f"  匹配内容: '{match.group()}'")
            
            # 执行替换
            formatted_journal_name = f"<strong><em>{full_name}</em></strong>"
            formatted_journal_info = re.sub(pattern, formatted_journal_name, journal_info, 1)
            print(f"  替换结果: {formatted_journal_info}")
            break
        else:
            print(f"  ✗ 未匹配")
    
    return formatted_journal_info

def debug_full_citation():
    # 完整引用测试
    full_citation = "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918."
    
    print("\n完整引用测试:")
    print(f"完整引用: {full_citation}")
    
    # 模拟解析过程
    parts = full_citation.split('. ')
    print(f"\n分割后的部分数量: {len(parts)}")
    for i, part in enumerate(parts):
        print(f"  部分 {i}: {part}")
    
    # 获取期刊信息部分（通常是第3部分）
    if len(parts) >= 3:
        journal_info = parts[2]
        print(f"\n期刊信息部分: {journal_info}")
        
        # 应用期刊名称转换
        sorted_journals = sorted(JOURNAL_FULL_NAMES.items(), key=lambda x: len(x[0]), reverse=True)
        
        formatted_journal_info = journal_info
        for abbr, full_name in sorted_journals:
            pattern = r'\b' + re.escape(abbr) + r'\b'
            if re.search(pattern, journal_info):
                formatted_journal_name = f"<strong><em>{full_name}</em></strong>"
                formatted_journal_info = re.sub(pattern, formatted_journal_name, journal_info, 1)
                print(f"  成功将 '{abbr}' 转换为 '{full_name}' 并加粗斜体显示")
                break
        
        # 更新部分并重组
        parts[2] = formatted_journal_info
        formatted_citation = '. '.join(parts)
        print(f"\n格式化后的完整引用:")
        print(formatted_citation)
        
        # 检查是否包含加粗斜体的期刊名称
        if "<strong><em>Nature Communications</em></strong>" in formatted_citation:
            print("\n✓ 期刊名称已成功转换并以加粗斜体格式显示!")
        else:
            print("\n✗ 期刊名称未正确转换")

if __name__ == "__main__":
    result = debug_journal_matching()
    debug_full_citation()