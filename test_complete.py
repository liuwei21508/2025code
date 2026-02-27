from app import format_citation
import json
import requests

# 测试完整功能
def test_complete_functionality():
    # 测试用例
    citation = "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918."
    
    corresponding_authors = ["Liu W", "Wang D"]
    co_first_authors = ["Tian R", "Xue Z"]
    
    print("完整功能测试:")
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
    
    # 检查期刊名称转换
    if "<strong><em>Nature Communications</em></strong>" in result:
        print("✓ 期刊名称正确转换并加粗斜体显示")
    else:
        print("✗ 期刊名称未正确转换")
    
    # 检查是否去除了DOI、PMID和PMCID
    if "doi:" not in result and "PMID:" not in result and "PMCID:" not in result:
        print("✓ 成功去除DOI、PMID和PMCID部分")
    else:
        print("✗ 未能完全去除DOI、PMID和PMCID部分")
    
    print("-" * 50)
    
    # 测试API端点
    print("测试API端点:")
    try:
        url = "http://localhost:5000/format"
        headers = {"Content-Type": "application/json"}
        data = {
            "citation": citation,
            "corresponding_authors": corresponding_authors,
            "co_first_authors": co_first_authors
        }
        
        response = requests.post(url, headers=headers, data=json.dumps(data))
        if response.status_code == 200:
            api_result = response.json()
            print("✓ API端点正常工作")
            print(f"API返回结果: {api_result['formatted_citation']}")
        else:
            print(f"✗ API端点返回错误: {response.status_code}")
    except Exception as e:
        print(f"✗ API测试失败: {e}")

if __name__ == "__main__":
    test_complete_functionality()