import requests
import json

# 测试上标格式功能
def test_superscript_format():
    print("上标格式测试:")
    print("=" * 50)
    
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
            
            # 检查上标格式
            if "<sup>#</sup>" in formatted_citation:
                print("✓ 共同第一作者正确使用上标#标记")
            else:
                print("✗ 共同第一作者未正确使用上标#标记")
                
            if "<sup>*</sup>" in formatted_citation:
                print("✓ 通讯作者正确使用上标*标记")
            else:
                print("✗ 通讯作者未正确使用上标*标记")
        else:
            print(f"✗ 引用格式化失败: {format_response.status_code}")
    except Exception as e:
        print(f"✗ 引用格式化测试失败: {e}")
    
    print("-" * 30)
    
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
            with open("superscript_test.doc", "wb") as f:
                f.write(export_response.content)
            print("✓ Word文档已保存为 superscript_test.doc")
            print("请在Word中打开此文件验证上标格式是否正确显示")
        else:
            print(f"✗ 导出到Word失败: {export_response.status_code}")
    except Exception as e:
        print(f"✗ 导出到Word测试失败: {e}")

if __name__ == "__main__":
    test_superscript_format()