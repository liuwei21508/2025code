from app import format_citation

# 测试期刊名称转换功能
def test_journal_conversion():
    # 测试用例
    test_cases = [
        # 测试 Nature Communications 转换
        {
            "input": "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918.",
            "expected_journal": "Nature Communications"
        },
        # 测试 Bioinformatics 转换
        {
            "input": "Smith A, Johnson B, Williams C. Advanced bioinformatics techniques for genomic analysis. Bioinformatics. 2025 Jan 1;37(5):123-130.",
            "expected_journal": "Bioinformatics"
        },
        # 测试 PLoS Computational Biology 转换
        {
            "input": "Brown D, Davis E. Novel approaches in computational biology. PLoS Comput Biol. 2025 Feb 15;18(3):e1009876.",
            "expected_journal": "PLOS Computational Biology"
        }
    ]
    
    print("期刊名称转换测试:")
    print("=" * 50)
    
    for i, case in enumerate(test_cases, 1):
        result = format_citation(case["input"])
        print(f"测试 {i}:")
        print(f"输入: {case['input']}")
        print(f"输出: {result}")
        
        # 检查是否包含期望的期刊名称
        if case["expected_journal"] in result:
            print(f"✓ 期刊名称 '{case['expected_journal']}' 正确转换并包含在结果中")
        else:
            # 检查是否包含加粗斜体的期刊名称
            formatted_journal = f"<strong><em>{case['expected_journal']}</em></strong>"
            if formatted_journal in result:
                print(f"✓ 期刊名称 '{case['expected_journal']}' 正确转换并以加粗斜体格式显示")
            else:
                print(f"✗ 期刊名称 '{case['expected_journal']}' 未正确转换")
        
        print("-" * 50)

if __name__ == "__main__":
    test_journal_conversion()