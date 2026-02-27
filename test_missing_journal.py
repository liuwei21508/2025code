from app import format_citation

# 测试缺失的期刊映射问题
def test_missing_journal():
    print("缺失期刊映射测试:")
    print("=" * 50)
    
    # 测试用例 - 包含ACS Sens的引用
    citation = "Cui B, Liu X, Ma J, Wu J, Wang Y, Ding H, Wang D, Liu Q, Zhang F. Phase-Sensitive Surface Plasmon Resonance Imaging with Polarization Modulation and Stokes Vector Measurement. ACS Sens. 2025 Oct 24;10(10):7690-7701"
    
    print(f"原始引用: {citation}")
    
    # 分割引用以分析结构
    parts = citation.split('. ')
    print(f"\n引用部分分析:")
    for i, part in enumerate(parts):
        print(f"  [{i}] {part}")
    
    print(f"\n期刊缩写应该是: ACS Sens")
    print(f"期刊全称应该是: ACS Sensors")
    print(f"日期部分应该是: 2025 Oct 24;10(10):7690-7701")
    
    # 测试格式化
    result = format_citation(citation)
    print(f"\n格式化结果: {result}")
    
    # 检查是否包含期刊格式化
    if "<strong><em>" in result and "</em></strong>" in result:
        print("\n✓ 期刊名称已被格式化")
    else:
        print("\n✗ 期刊名称未被格式化")

if __name__ == "__main__":
    test_missing_journal()