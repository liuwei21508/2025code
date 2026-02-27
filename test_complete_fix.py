import requests
import json

# 完整功能测试
def test_complete_functionality():
    print("完整功能测试:")
    print("=" * 60)
    
    # 测试用例
    citations = [
        "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918.",
        "Smith A, Johnson B, Williams C. Advanced bioinformatics techniques for genomic analysis. Bioinformatics. 2025 Jan 1;37(5):123-130. doi: 10.1093/bioinformatics/btz987."
    ]
    
    corresponding_authors = ["Liu W", "Wang D", "Williams C"]
    co_first_authors = ["Tian R", "Xue Z", "Smith A"]
    
    # 1. 测试批量格式化
    print("1. 测试批量格式化:")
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
            
            # 验证格式
            for i, formatted in enumerate(result['formatted_citations']):
                print(f"  第{i+1}条:")
                
                # 检查作者格式
                has_co_first = "#" in formatted
                has_corresponding = "*" in formatted
                has_journal_format = "<strong><em>" in formatted and "</em></strong>" in formatted
                
                if has_co_first and has_corresponding and has_journal_format:
                    print(f"    ✓ 格式完全正确")
                else:
                    print(f"    ✗ 格式有问题")
                    if not has_co_first:
                        print(f"      - 缺少共同第一作者标记#")
                    if not has_corresponding:
                        print(f"      - 缺少通讯作者标记*")
                    if not has_journal_format:
                        print(f"      - 期刊名称格式不正确")
        else:
            print(f"✗ 批量格式化失败: {response.status_code}")
    except Exception as e:
        print(f"✗ 批量格式化测试失败: {e}")
    
    print("-" * 40)
    
    # 2. 测试批量导出Word
    print("2. 测试批量导出Word:")
    try:
        # 先获取格式化结果
        response = requests.post(batch_url, headers=headers, data=json.dumps(data))
        if response.status_code == 200:
            result = response.json()
            
            # 测试导出
            export_url = "http://localhost:5000/export_batch_word"
            export_data = {
                "content": "<br><br>".join(result['formatted_citations'])
            }
            
            export_response = requests.post(export_url, headers=headers, data=json.dumps(export_data))
            if export_response.status_code == 200:
                print("✓ 批量导出到Word成功")
                # 保存文件
                with open("complete_test_batch.doc", "wb") as f:
                    f.write(export_response.content)
                print("✓ 批量Word文档已保存为 complete_test_batch.doc")
                print("  请验证文档中:")
                print("  - 所有引用的期刊名称都保持加粗斜体格式")
                print("  - 从第一条到最后一条都正确")
            else:
                print(f"✗ 批量导出到Word失败: {export_response.status_code}")
        else:
            print(f"✗ 获取格式化结果失败: {response.status_code}")
    except Exception as e:
        print(f"✗ 批量导出测试失败: {e}")

if __name__ == "__main__":
    test_complete_functionality()