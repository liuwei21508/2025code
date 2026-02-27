from app import format_citation

# 测试作者格式化功能
def test_author_formatting():
    # 测试用例
    citation = "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918."
    
    corresponding_authors = ["Liu W", "Wang D"]
    co_first_authors = ["Tian R", "Xue Z"]
    
    print("作者格式化测试:")
    print("=" * 50)
    print(f"输入引用: {citation}")
    print(f"通讯作者: {corresponding_authors}")
    print(f"共同第一作者: {co_first_authors}")
    
    result = format_citation(citation, corresponding_authors, co_first_authors)
    print(f"输出结果: {result}")
    
    # 检查共同第一作者标记
    if "Tian R#" in result and "Xue Z#" in result:
        print("✓ 共同第一作者正确标记")
    else:
        print("✗ 共同第一作者未正确标记")
    
    # 检查通讯作者标记
    if "<strong>Liu W*</strong>" in result and "<strong>Wang D*</strong>" in result:
        print("✓ 通讯作者正确标记并加粗")
    else:
        print("✗ 通讯作者未正确标记或加粗")
    
    print("-" * 50)

if __name__ == "__main__":
    test_author_formatting()