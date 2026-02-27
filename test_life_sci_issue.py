from app import format_citation

# 测试Life Sci期刊格式化问题
def test_life_sci_formatting():
    print("Life Sci期刊格式化测试:")
    print("=" * 50)
    
    # 测试用例 - 包含Life Sci的引用
    citation = "Zhang J, Yang F, Sun X, Gao L, Yan J, Chen X, Gu Y, Song S, Hu F, Lin X, Duttwyler S, Cheng H, van der Veen S. 2-Hydroxychalcone is a gonococcal-specific antimicrobial with activity against elongation factor Tu and butanediol dehydrogenase. Life Sci. 2025 Nov 15;381:123994. doi: 10.1016/j.lfs.2025.123994. Epub 2025 Sep 25. PMID: 41015385."
    
    print(f"原始引用: {citation}")
    
    # 分割引用以分析结构
    parts = citation.split('. ')
    print(f"\n引用部分分析:")
    for i, part in enumerate(parts):
        print(f"  [{i}] {part}")
    
    print(f"\n期刊缩写应该是: Life Sci")
    print(f"期刊全称应该是: Life Sciences")
    print(f"日期部分应该是: 2025 Nov 15;381:123994")
    
    # 测试格式化
    result = format_citation(citation)
    print(f"\n格式化结果: {result}")
    
    # 检查是否包含期刊格式化
    if "<strong><em>" in result and "</em></strong>" in result:
        print("\n✓ 期刊名称已被格式化")
    else:
        print("\n✗ 期刊名称未被格式化")

if __name__ == "__main__":
    test_life_sci_formatting()