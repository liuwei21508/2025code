from app import format_citation

# 测试去除DOI、PMID和PMCID部分的功能
def test_remove_identifiers():
    # 测试用例
    test_cases = [
        {
            "input": "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918.",
            "description": "完整引用，包含DOI、PMID和PMCID"
        },
        {
            "input": "Smith A, Johnson B, Williams C. Advanced bioinformatics techniques for genomic analysis. Bioinformatics. 2025 Jan 1;37(5):123-130. doi: 10.1093/bioinformatics/btz987.",
            "description": "只包含DOI的引用"
        },
        {
            "input": "Brown D, Davis E. Novel approaches in computational biology. PLoS Comput Biol. 2025 Feb 15;18(3):e1009876. PMID: 41053020;",
            "description": "只包含PMID的引用"
        }
    ]
    
    print("去除DOI、PMID和PMCID部分测试:")
    print("=" * 60)
    
    for i, case in enumerate(test_cases, 1):
        print(f"测试 {i}: {case['description']}")
        print(f"输入: {case['input']}")
        
        result = format_citation(case["input"], corresponding_authors=["Liu W", "Wang D"], co_first_authors=["Tian R", "Xue Z"])
        print(f"输出: {result}")
        
        # 检查是否去除了DOI、PMID和PMCID
        if "doi:" not in result and "PMID:" not in result and "PMCID:" not in result:
            print("✓ 成功去除DOI、PMID和PMCID部分")
        else:
            print("✗ 未能完全去除DOI、PMID和PMCID部分")
        
        print("-" * 60)

if __name__ == "__main__":
    test_remove_identifiers()