from flask import Flask, render_template, request, jsonify, send_file
import os
import sys

# 导入爬虫类
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deepseek_python_20260226_589c1d import ZJUProfessorPublicationCrawler

app = Flask(__name__)

# 存储任务结果（简单内存存储）
task_results = {}

@app.route('/')
def index():
    """首页"""
    return render_template('index.html')

@app.route('/api/search', methods=['POST'])
def search():
    """搜索API"""
    try:
        data = request.json
        professor_name = data.get('professor_name', '').strip()
        affiliation = data.get('affiliation', 'Zhejiang University').strip()
        department = data.get('department', 'School of Medicine').strip()
        start_year = data.get('start_year')
        end_year = data.get('end_year')
        max_results = data.get('max_results', 100)
        enable_letpub = data.get('enable_letpub', False)
        
        if not professor_name:
            return jsonify({'success': False, 'error': '请输入老师姓名'})
        
        # 转换年份为整数
        if start_year:
            start_year = int(start_year)
        if end_year:
            end_year = int(end_year)
        
        # 初始化爬虫
        crawler = ZJUProfessorPublicationCrawler(
            professor_name=professor_name,
            affiliation=affiliation,
            department=department,
            enable_letpub=enable_letpub
        )
        
        # 搜索文章
        papers = crawler.search_publications(
            start_year=start_year,
            end_year=end_year,
            max_results=max_results
        )
        
        # 获取统计信息
        stats = crawler.get_publication_stats(papers)
        
        # 生成文件名
        import datetime
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = professor_name.replace(' ', '_')
        
        excel_filename = f"{safe_name}_publications_{timestamp}.xlsx"
        nlm_filename = f"{safe_name}_nlm_citations_{timestamp}.txt"
        
        excel_path = os.path.join('downloads', excel_filename)
        nlm_path = os.path.join('downloads', nlm_filename)
        
        # 确保downloads目录存在
        os.makedirs('downloads', exist_ok=True)
        
        # 导出文件
        crawler.export_to_excel(stats, excel_path)
        crawler.export_nlm_citations(stats, nlm_path)
        
        # 保存任务结果
        task_id = f"{safe_name}_{timestamp}"
        task_results[task_id] = {
            'excel': excel_path,
            'nlm': nlm_path,
            'stats': stats
        }
        
        return jsonify({
            'success': True,
            'task_id': task_id,
            'stats': {
                'total_papers': stats['total_papers'],
                'target_author_papers': stats['target_author_papers'],
                'years': stats['years'],
                'journals': stats['journals'],
                'papers_list': stats['papers_list'][:10]  # 只返回前10条用于预览
            }
        })
        
    except Exception as e:
        import traceback
        return jsonify({'success': False, 'error': str(e), 'traceback': traceback.format_exc()})

@app.route('/api/download/<file_type>/<task_id>')
def download(file_type, task_id):
    """下载文件"""
    if task_id not in task_results:
        return jsonify({'success': False, 'error': '任务不存在'})
    
    task = task_results[task_id]
    
    if file_type == 'excel':
        file_path = task['excel']
        filename = os.path.basename(file_path)
        mimetype = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    elif file_type == 'nlm':
        file_path = task['nlm']
        filename = os.path.basename(file_path)
        mimetype = 'text/plain'
    else:
        return jsonify({'success': False, 'error': '不支持的文件类型'})
    
    if not os.path.exists(file_path):
        return jsonify({'success': False, 'error': '文件不存在'})
    
    return send_file(file_path, as_attachment=True, download_name=filename, mimetype=mimetype)

@app.route('/api/stats/<task_id>')
def get_stats(task_id):
    """获取完整统计信息"""
    if task_id not in task_results:
        return jsonify({'success': False, 'error': '任务不存在'})
    
    return jsonify({
        'success': True,
        'stats': task_results[task_id]['stats']
    })

if __name__ == '__main__':
    # 创建downloads目录
    os.makedirs('downloads', exist_ok=True)
    
    PORT = 5001  # 使用5001端口，避免与文献引用网页冲突
    
    print("="*60)
    print("浙江大学老师通讯作者文章统计爬虫 - Web版")
    print("="*60)
    print(f"访问地址: http://127.0.0.1:{PORT}")
    print("="*60)
    
    app.run(debug=True, host='0.0.0.0', port=PORT)