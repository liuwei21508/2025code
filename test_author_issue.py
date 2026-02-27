from app import format_citation

# 测试作者格式化问题
def test_author_formatting_issue():
    # 测试用例
    citation = "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918."
    
    corresponding_authors = ["Liu W", "Wang D"]
    co_first_authors = ["Tian R", "Xue Z"]
    
    print("作者格式化问题测试:")
    print("=" * 50)
    print(f"输入引用: {citation}")
    print(f"通讯作者: {corresponding_authors}")
    print(f"共同第一作者: {co_first_authors}")
    
    result = format_citation(citation, corresponding_authors, co_first_authors)
    print(f"输出结果: {result}")
    
    # 分析作者部分
    authors_part = result.split(". ")[0]
    print(f"作者部分: {authors_part}")
    
    authors = authors_part.split(", ")
    print("各作者格式:")
    for i, author in enumerate(authors):
        print(f"  {i+1}. {author}")
    
    # 检查共同第一作者标记
    tian_found = False
    xue_found = False
    for author in authors:
        if "Tian R#" in author:
            tian_found = True
        if "Xue Z#" in author:
            xue_found = True
    
    if tian_found and xue_found:
        print("✓ 共同第一作者正确标记")
    else:
        print("✗ 共同第一作者未正确标记")
        if not tian_found:
            print("  - Tian R 未标记为共同第一作者")
        if not xue_found:
            print("  - Xue Z 未标记为共同第一作者")
    
    # 检查通讯作者标记
    liu_found = False
    wang_found = False
    for author in authors:
        if "<strong>Liu W*</strong>" in author:
            liu_found = True
        if "<strong>Wang D*</strong>" in author:
            wang_found = True
    
    if liu_found and wang_found:
        print("✓ 通讯作者正确标记并加粗")
    else:
        print("✗ 通讯作者未正确标记或加粗")
        if not liu_found:
            print("  - Liu W 未标记为通讯作者")
        if not wang_found:
            print("  - Wang D 未标记为通讯作者")

if __name__ == "__main__":
    test_author_formatting_issue()