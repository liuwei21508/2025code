from app import format_citation

# 测试期刊名称识别问题
def test_journal_identification():
    print("期刊名称识别测试:")
    print("=" * 50)
    
    # 测试用例 - 您提供的示例
    citation = "Zhou Y, Li J, Wang D, Peng L, Chen K. Multimodal relationships and multifactorial associations between oral microecological and neurodegenerative diseases. Neuropharmacology. 2026 Feb 1;283:110760. doi: 10.1016/j.neuropharm.2025.110760. Epub 2025 Nov 4. PMID: 41197947."
    
    print(f"原始引用: {citation}")
    
    # 分割引用以分析结构
    parts = citation.split('. ')
    print(f"\n引用部分分析:")
    for i, part in enumerate(parts):
        print(f"  [{i}] {part}")
    
    print(f"\n期刊名称应该是: Neuropharmacology")
    print(f"日期部分应该是: 2026 Feb 1;283:110760")
    
    # 测试格式化
    result = format_citation(citation)
    print(f"\n格式化结果: {result}")
    
    # 检查期刊名称是否正确识别和格式化
    if "<strong><em>Neuropharmacology</em></strong>" in result:
        print("✓ 期刊名称正确识别并格式化")
    else:
        print("✗ 期刊名称未正确识别或格式化")
        print("  可能的原因:")
        print("  1. 'Neuropharmacology' 不在期刊全称映射中")
        print("  2. 期刊识别逻辑有问题")

if __name__ == "__main__":
    test_journal_identification()