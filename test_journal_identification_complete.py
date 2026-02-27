from app import format_citation

# 全面测试期刊名称识别功能
def test_journal_identification_complete():
    print("全面期刊名称识别测试:")
    print("=" * 60)
    
    # 测试用例
    test_cases = [
        {
            "citation": "Zhou Y, Li J, Wang D, Peng L, Chen K. Multimodal relationships and multifactorial associations between oral microecological and neurodegenerative diseases. Neuropharmacology. 2026 Feb 1;283:110760. doi: 10.1016/j.neuropharm.2025.110760. Epub 2025 Nov 4. PMID: 41197947.",
            "expected_journal": "Neuropharmacology",
            "description": "包含日期的引用"
        },
        {
            "citation": "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918.",
            "expected_journal": "Nature Communications",
            "description": "原始示例引用"
        },
        {
            "citation": "Smith A, Johnson B, Williams C. Advanced bioinformatics techniques for genomic analysis. Bioinformatics. 2025 Jan 1;37(5):123-130.",
            "expected_journal": "Bioinformatics",
            "description": "简单格式引用"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n测试 {i}: {test_case['description']}")
        print(f"原始引用: {test_case['citation']}")
        
        # 测试格式化
        result = format_citation(test_case['citation'])
        print(f"格式化结果: {result}")
        
        # 检查期刊名称是否正确识别和格式化
        expected_formatted = f"<strong><em>{test_case['expected_journal']}</em></strong>"
        if expected_formatted in result:
            print(f"✓ 期刊名称 '{test_case['expected_journal']}' 正确识别并格式化")
        else:
            print(f"✗ 期刊名称 '{test_case['expected_journal']}' 未正确识别或格式化")
            
        # 分析引用结构
        parts = test_case['citation'].split('. ')
        print(f"  引用结构分析:")
        for j, part in enumerate(parts):
            print(f"    [{j}] {part}")
            if '202' in part and j > 0:  # 可能是日期部分
                print(f"      -> 前一个部分 [{j-1}] 可能是期刊名称: {parts[j-1]}")

if __name__ == "__main__":
    test_journal_identification_complete()