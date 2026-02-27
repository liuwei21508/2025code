import requests
import json

# 测试单个引用格式化
def test_single_format():
    url = "http://localhost:5000/format"
    headers = {"Content-Type": "application/json"}
    
    # 测试数据
    data = {
        "citation": "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918.",
        "corresponding_authors": ["Liu W", "Wang D"],
        "co_first_authors": ["Tian R", "Xue Z"]
    }
    
    response = requests.post(url, headers=headers, data=json.dumps(data))
    print("单个引用格式化测试:")
    print(response.json())
    print("\n")

# 测试期刊名称转换功能
def test_journal_conversion():
    url = "http://localhost:5000/format"
    headers = {"Content-Type": "application/json"}
    
    # 测试不同的期刊缩写转换
    test_cases = [
        {
            "citation": "Smith A, Johnson B, Williams C. Advanced bioinformatics techniques for genomic analysis. Bioinformatics. 2025 Jan 1;37(5):123-130.",
            "corresponding_authors": ["Williams C"],
            "co_first_authors": ["Smith A"]
        },
        {
            "citation": "Brown D, Davis E. Novel approaches in computational biology. PLoS Comput Biol. 2025 Feb 15;18(3):e1009876.",
            "corresponding_authors": ["Davis E"],
            "co_first_authors": []
        }
    ]
    
    print("期刊名称转换测试:")
    for i, case in enumerate(test_cases):
        response = requests.post(url, headers=headers, data=json.dumps(case))
        print(f"测试 {i+1}:")
        print(response.json()['formatted_citation'])
        print("\n")

# 测试批量引用格式化
def test_batch_format():
    url = "http://localhost:5000/batch_format"
    headers = {"Content-Type": "application/json"}
    
    # 测试数据
    data = {
        "citations": [
            "Tian R, Xue Z, Chen Y, Qi Y, Zhang J, Yuan J, Ruan D, Lin J, Liu J, Wang D, Ye Y, Liu W. Integrating cross-sample and cross-modal data for spatial transcriptomics and metabolomics with SpatialMETA. Nat Commun. 2025 Oct 6;16(1):8855. doi: 10.1038/s41467-025-63915-z. PMID: 41053019; PMCID: PMC12500918.",
            "Smith A, Johnson B, Williams C. Advanced bioinformatics techniques for genomic analysis. Bioinformatics. 2025 Jan 1;37(5):123-130."
        ],
        "corresponding_authors": ["Liu W", "Wang D", "Williams C"],
        "co_first_authors": ["Tian R", "Xue Z", "Smith A"]
    }
    
    response = requests.post(url, headers=headers, data=json.dumps(data))
    print("批量引用格式化测试:")
    print(response.json())

if __name__ == "__main__":
    test_single_format()
    test_journal_conversion()
    test_batch_format()