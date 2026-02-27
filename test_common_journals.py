from app import format_citation

# 测试常见期刊格式化功能
def test_common_journals_formatting():
    print("常见期刊格式化测试:")
    print("=" * 60)
    
    # 测试用例 - 包含多种常见期刊
    test_cases = [
        {
            "citation": "Zhang J, Yang F, Sun X, Gao L, Yan J, Chen X, Gu Y, Song S, Hu F, Lin X, Duttwyler S, Cheng H, van der Veen S. 2-Hydroxychalcone is a gonococcal-specific antimicrobial with activity against elongation factor Tu and butanediol dehydrogenase. Life Sci. 2025 Nov 15;381:123994. doi: 10.1016/j.lfs.2025.123994. Epub 2025 Sep 25. PMID: 41015385.",
            "description": "Life Sci 期刊测试"
        },
        {
            "citation": "Cui B, Liu X, Ma J, Wu J, Wang Y, Ding H, Wang D, Liu Q, Zhang F. Phase-Sensitive Surface Plasmon Resonance Imaging with Polarization Modulation and Stokes Vector Measurement. ACS Sens. 2025 Oct 24;10(10):7690-7701",
            "description": "ACS Sens 期刊测试"
        },
        {
            "citation": "Zhou Y, Li J, Wang D, Peng L, Chen K. Multimodal relationships and multifactorial associations between oral microecological and neurodegenerative diseases. Neuropharmacology. 2026 Feb 1;283:110760. doi: 10.1016/j.neuropharm.2025.110760. Epub 2025 Nov 4. PMID: 41197947.",
            "description": "Neuropharmacology 期刊测试"
        },
        {
            "citation": "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918.",
            "description": "Nat Commun 期刊测试"
        }
    ]
    
    corresponding_authors = ["Wang D", "Liu W"]
    co_first_authors = ["Zhang J", "Cui B", "Zhou Y", "Tian R"]
    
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
    test_common_journals_formatting()