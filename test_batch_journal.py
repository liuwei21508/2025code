from app import format_citation

# 测试批量处理中期刊名称识别问题
def test_batch_journal_identification():
    print("批量处理期刊名称识别测试:")
    print("=" * 60)
    
    # 测试用例
    citations = [
        "Zhou Y, Li J, Wang D, Peng L, Chen K. Multimodal relationships and multifactorial associations between oral microecological and neurodegenerative diseases. Neuropharmacology. 2026 Feb 1;283:110760. doi: 10.1016/j.neuropharm.2025.110760. Epub 2025 Nov 4. PMID: 41197947.",
        "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918."
    ]
    
    corresponding_authors = ["Wang D", "Liu W"]
    co_first_authors = ["Zhou Y", "Tian R", "Xue Z"]
    
    print("测试引用:")
    for i, citation in enumerate(citations):
        print(f"[{i+1}] {citation}")
    
    print("\n格式化结果:")
    print("=" * 60)
    
    formatted_citations = []
    for i, citation in enumerate(citations):
        formatted = format_citation(citation, corresponding_authors, co_first_authors)
        formatted_citations.append(f"[{i+1}] {formatted}")
        print(f"[{i+1}] {formatted}")
        print()

if __name__ == "__main__":
    test_batch_journal_identification()