import requests
import json

# 测试最终功能
def test_final_functionality():
    print("最终功能测试:")
    print("=" * 50)
    
    # 测试用例
    citation = "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918."
    
    corresponding_authors = ["Liu W", "Wang D"]
    co_first_authors = ["Tian R", "Xue Z"]
    
    # 1. 测试单个引用格式化
    print("1. 测试单个引用格式化:")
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
            print("✓ 单个引用格式化成功")
            print(f"格式化结果: {formatted_citation}")
            
            # 检查作者格式
            if "Tian R#" in formatted_citation and "Xue Z#" in formatted_citation:
                print("✓ 共同第一作者正确标记")
            else:
                print("✗ 共同第一作者未正确标记")
                
            if "<strong>Liu W*</strong>" in formatted_citation and "<strong>Wang D*</strong>" in formatted_citation:
                print("✓ 通讯作者正确标记并加粗")
            else:
                print("✗ 通讯作者未正确标记或加粗")
        else:
            print(f"✗ 单个引用格式化失败: {format_response.status_code}")
    except Exception as e:
        print(f"✗ 单个引用格式化测试失败: {e}")
    
    print("-" * 30)
    
    # 2. 测试批量引用格式化
    print("2. 测试批量引用格式化:")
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
            print("✓ 批量引用格式化成功")
            for i, formatted in enumerate(batch_result['formatted_citations']):
                print(f"  [{i+1}] {formatted}")
        else:
            print(f"✗ 批量引用格式化失败: {batch_response.status_code}")
    except Exception as e:
        print(f"✗ 批量引用格式化测试失败: {e}")
    
    print("-" * 30)
    
    # 3. 测试单个导出到Word
    print("3. 测试单个导出到Word:")
    try:
        export_url = "http://localhost:5000/export_word"
        export_data = {
            "content": formatted_citation
        }
        
        export_response = requests.post(export_url, headers=format_headers, data=json.dumps(export_data))
        if export_response.status_code == 200:
            print("✓ 单个导出到Word成功")
            # 保存文件
            with open("single_export.doc", "wb") as f:
                f.write(export_response.content)
            print("✓ 单个Word文档已保存为 single_export.doc")
        else:
            print(f"✗ 单个导出到Word失败: {export_response.status_code}")
    except Exception as e:
        print(f"✗ 单个导出到Word测试失败: {e}")
    
    print("-" * 30)
    
    # 4. 测试批量导出到Word
    print("4. 测试批量导出到Word:")
    try:
        batch_export_url = "http://localhost:5000/export_batch_word"
        batch_export_data = {
            "content": "\n\n".join(batch_result['formatted_citations'])
        }
        
        batch_export_response = requests.post(batch_export_url, headers=format_headers, data=json.dumps(batch_export_data))
        if batch_export_response.status_code == 200:
            print("✓ 批量导出到Word成功")
            # 保存文件
            with open("batch_export.doc", "wb") as f:
                f.write(batch_export_response.content)
            print("✓ 批量Word文档已保存为 batch_export.doc")
        else:
            print(f"✗ 批量导出到Word失败: {batch_export_response.status_code}")
    except Exception as e:
        print(f"✗ 批量导出到Word测试失败: {e}")

if __name__ == "__main__":
    test_final_functionality()