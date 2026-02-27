import requests
import json

# 测试Word文档导出功能
def test_word_export():
    # 测试用例
    citation = "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918."
    
    corresponding_authors = ["Liu W", "Wang D"]
    co_first_authors = ["Tian R", "Xue Z"]
    
    print("Word文档导出测试:")
    print("=" * 50)
    
    # 首先格式化引用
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
            
            # 测试导出到Word
            export_url = "http://localhost:5000/export_word"
            export_headers = {"Content-Type": "application/json"}
            export_data = {
                "content": formatted_citation
            }
            
            export_response = requests.post(export_url, headers=export_headers, data=json.dumps(export_data))
            if export_response.status_code == 200:
                print("✓ Word文档导出成功")
                print(f"响应头: {export_response.headers}")
                # 保存到文件进行验证
                with open("test_export.doc", "wb") as f:
                    f.write(export_response.content)
                print("✓ Word文档已保存为 test_export.doc")
            else:
                print(f"✗ Word文档导出失败: {export_response.status_code}")
        else:
            print(f"✗ 引用格式化失败: {format_response.status_code}")
    except Exception as e:
        print(f"✗ 测试失败: {e}")

if __name__ == "__main__":
    test_word_export()