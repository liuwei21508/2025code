from app import format_citation

# 测试新增期刊格式化功能
def test_new_journals_formatting():
    print("新增期刊格式化测试:")
    print("=" * 60)
    
    # 测试用例 - 包含新增的期刊
    test_cases = [
        {
            "citation": "Smith J, Johnson A, Brown B. Novel therapeutic approaches in cancer treatment. Nat Commun. 2025 Jan 1;16(1):123. doi: 10.1038/s41467-025-12345-6.",
            "description": "Nature Communications 期刊测试"
        },
        {
            "citation": "Lee M, Chen K, Wang L. Advanced machine learning algorithms for genomic analysis. Nat Mach Intell. 2025 Feb 15;7(2):89-95.",
            "description": "Nature Machine Intelligence 期刊测试"
        },
        {
            "citation": "Garcia R, Martinez P, Lopez S. Revolutionary advances in stem cell research. Cell Stem Cell. 2025 Mar 5;25(3):345-358.",
            "description": "Cell Stem Cell 期刊测试"
        },
        {
            "citation": "Anderson T, Wilson D, Taylor F. Breakthrough discoveries in immunology. Immunity. 2025 Apr 20;58(4):567-579.",
            "description": "Immunity 期刊测试"
        },
        {
            "citation": "Thompson E, Davis H, Miller G. Innovative approaches to drug discovery. ACS Catal. 2025 May 10;15(19):11223-11235.",
            "description": "ACS Catalysis 期刊测试"
        }
    ]
    
    corresponding_authors = ["Smith J", "Lee M"]
    co_first_authors = ["Garcia R", "Thompson E"]
    
    for i, test_case in enumerate(test_cases):
        print(f"\n测试 {i+1}: {test_case['description']}")
        print("-" * 40)
        
        # 测试格式化
        result = format_citation(test_case['citation'], corresponding_authors, co_first_authors)
        print(f"格式化结果: {result}")
        
        # 检查是否包含期刊格式化
        if "<strong><em>" in result and "</em></strong>" in result:
            print("✓ 期刊名称已被正确格式化")
        else:
            print("✗ 期刊名称未被格式化")

if __name__ == "__main__":
    test_new_journals_formatting()