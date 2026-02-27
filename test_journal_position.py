from app import format_citation

# 测试期刊位置识别问题
def test_journal_position():
    print("期刊位置识别测试:")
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

if __name__ == "__main__":
    test_journal_position()