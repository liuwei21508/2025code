import requests
import json

# 测试批量处理修复后的功能
def test_batch_fix():
    print("批量处理修复测试:")
    print("=" * 50)
    
    # 测试用例
    citations = [
        "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918.",
        "Smith A, Johnson B, Williams C. Advanced bioinformatics techniques for genomic analysis. Bioinformatics. 2025 Jan 1;37(5):123-130. doi: 10.1093/bioinformatics/btz987."
    ]
    
    corresponding_authors = ["Liu W", "Wang D", "Williams C"]
    co_first_authors = ["Tian R", "Xue Z", "Smith A"]
    
    # 测试批量格式化
    batch_url = "http://localhost:5000/batch_format"
    headers = {"Content-Type": "application/json"}
    data = {
        "citations": citations,
        "corresponding_authors": corresponding_authors,
        "co_first_authors": co_first_authors
    }
    
    try:
        response = requests.post(batch_url, headers=headers, data=json.dumps(data))
        if response.status_code == 200:
            result = response.json()
            print("✓ 批量格式化成功")
            
            # 检查每条引用的格式
            for i, formatted in enumerate(result['formatted_citations']):
                print(f"\n[{i+1}] {formatted}")
                
                # 检查作者格式
                if "#" in formatted:
                    print(f"  ✓ 第{i+1}条引用包含共同第一作者标记#")
                else:
                    print(f"  ✗ 第{i+1}条引用不包含共同第一作者标记#")
                    
                if "*" in formatted:
                    print(f"  ✓ 第{i+1}条引用包含通讯作者标记*")
                else:
                    print(f"  ✗ 第{i+1}条引用不包含通讯作者标记*")
                
                # 检查期刊名称格式
                if "<strong><em>" in formatted and "</em></strong>" in formatted:
                    print(f"  ✓ 第{i+1}条引用期刊名称格式正确")
                else:
                    print(f"  ✗ 第{i+1}条引用期刊名称格式不正确")
        else:
            print(f"✗ 批量格式化失败: {response.status_code}")
    except Exception as e:
        print(f"✗ 测试失败: {e}")
    
    print("\n" + "=" * 50)
    print("测试完成，请在Web界面中验证批量导出Word功能")

if __name__ == "__main__":
    test_batch_fix()