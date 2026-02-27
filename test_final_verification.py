import requests
import json

# 最终验证测试
def test_final_verification():
    print("最终验证测试:")
    print("=" * 60)
    
    # 测试用例
    citations = [
        "Zhou Y, Li J, Wang D, Peng L, Chen K. Multimodal relationships and multifactorial associations between oral microecological and neurodegenerative diseases. Neuropharmacology. 2026 Feb 1;283:110760. doi: 10.1016/j.neuropharm.2025.110760. Epub 2025 Nov 4. PMID: 41197947.",
        "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918."
    ]
    
    corresponding_authors = ["Wang D", "Liu W"]
    co_first_authors = ["Zhou Y", "Tian R", "Xue Z"]
    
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
            print("  ✓ 批量格式化成功")
            for i, formatted in enumerate(result['formatted_citations']):
                print(f"    [{i+1}] {formatted}")
        else:
            print(f"  ✗ 批量格式化失败: {response.status_code}")
            return
    except Exception as e:
        print(f"  ✗ 批量格式化出错: {e}")
        return
    
    print("\n2. 测试批量导出到Word:")
    export_url = "http://localhost:5000/export_batch_word"
    content = "<br><br>".join(result['formatted_citations'])
    export_data = {
        "content": content
    }
    
    try:
        response = requests.post(export_url, headers=headers, data=json.dumps(export_data))
        if response.status_code == 200:
            # 保存Word文档
            with open("final_verification_batch.doc", "wb") as f:
                f.write(response.content)
            print("  ✓ 批量导出到Word成功")
            print("  ✓ 批量Word文档已保存为 final_verification_batch.doc")
        else:
            print(f"  ✗ 批量导出到Word失败: {response.status_code}")
    except Exception as e:
        print(f"  ✗ 批量导出到Word出错: {e}")

if __name__ == "__main__":
    test_final_verification()