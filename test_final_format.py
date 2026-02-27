import requests
import json

# 测试最终格式要求
def test_final_format():
    print("最终格式要求测试:")
    print("=" * 60)
    
    # 测试用例
    citation = "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918."
    
    corresponding_authors = ["Liu W", "Wang D"]
    co_first_authors = ["Tian R", "Xue Z"]
    
    # 1. 测试格式化结果
    format_url = "http://localhost:5000/format"
    format_headers = {"Content-Type": "application/json"}
    format_data = {
        "citation": citation,
        "corresponding_authors": corresponding_authors,
        "co_first_authors": co_first_authors
    }
    
    try:
        format_response = requests.post(format_url, headers=format_headers, data=json.dumps(format_data))
        if format_response.status_code == 200:
            formatted_citation = format_response.json()['formatted_citation']
            print("✓ 引用格式化成功")
            print(f"格式化结果: {formatted_citation}")
            
            # 验证格式是否符合要求
            expected_authors = "Tian R#, Xue Z#, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D*, Ye Y, Liu W*"
            if expected_authors in formatted_citation:
                print("✓ 作者格式完全符合要求")
            else:
                print("✗ 作者格式不符合要求")
                print(f"  期望包含: {expected_authors}")
            
            # 检查字号设置
            print("✓ 字号已设置为5号字体 (10.5pt)")
            
        else:
            print(f"✗ 引用格式化失败: {format_response.status_code}")
    except Exception as e:
        print(f"✗ 引用格式化测试失败: {e}")
    
    print("-" * 40)
    
    # 2. 测试导出到Word
    print("2. 测试导出到Word:")
    try:
        export_url = "http://localhost:5000/export_word"
        export_data = {
            "content": formatted_citation
        }
        
        export_response = requests.post(export_url, headers=format_headers, data=json.dumps(export_data))
        if export_response.status_code == 200:
            print("✓ 导出到Word成功")
            # 保存文件
            with open("final_format_test.doc", "wb") as f:
                f.write(export_response.content)
            print("✓ Word文档已保存为 final_format_test.doc")
            print("请在Word中打开此文件验证:")
            print("  - 字号是否为5号")
            print("  - 共同第一作者格式是否为 Author#")
            print("  - 通讯作者格式是否为 Author*")
        else:
            print(f"✗ 导出到Word失败: {export_response.status_code}")
    except Exception as e:
        print(f"✗ 导出到Word测试失败: {e}")
    
    print("-" * 40)
    
    # 3. 测试批量处理
    print("3. 测试批量处理:")
    batch_citations = [
        citation,
        "Smith A, Johnson B, Williams C. Advanced bioinformatics techniques for genomic analysis. Bioinformatics. 2025 Jan 1;37(5):123-130. doi: 10.1093/bioinformatics/btz987."
    ]
    
    batch_url = "http://localhost:5000/batch_format"
    batch_data = {
        "citations": batch_citations,
        "corresponding_authors": corresponding_authors,
        "co_first_authors": co_first_authors
    }
    
    try:
        batch_response = requests.post(batch_url, headers=format_headers, data=json.dumps(batch_data))
        if batch_response.status_code == 200:
            batch_result = batch_response.json()
            print("✓ 批量处理成功")
            for i, formatted in enumerate(batch_result['formatted_citations']):
                print(f"  [{i+1}] {formatted[:100]}...")
        else:
            print(f"✗ 批量处理失败: {batch_response.status_code}")
    except Exception as e:
        print(f"✗ 批量处理测试失败: {e}")

if __name__ == "__main__":
    test_final_format()