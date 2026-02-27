"""
浙江大学老师通讯作者文章统计爬虫框架
支持: 更改时间范围、更改老师姓名、单位限定
输出: PubMed数据 + NLM引用格式
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re
from datetime import datetime
from typing import List, Dict, Optional, Tuple, Any
import logging
from urllib.parse import quote, urlencode
import json
from xml.etree import ElementTree as ET
import sqlite3
import os

# LetPub 期刊信息缓存数据库路径
LETUB_CACHE_DB = 'journal_cache.db'

class ZJUProfessorPublicationCrawler:
    """
    浙江大学老师通讯作者文章爬虫
    基于PubMed数据库，支持NLM引用格式
    """
    
    def __init__(self, professor_name: str, affiliation: str = "Zhejiang University", 
                 department: str = "School of Medicine", enable_letpub: bool = False):
        """
        初始化爬虫
        
        Args:
            professor_name: 老师姓名（中文或英文）
            affiliation: 单位名称，默认浙江大学
            department: 学院/系，默认医学院
            enable_letpub: 是否启用LetPub查询IF和JCR分区（默认关闭）
        """
        self.professor_name = professor_name
        self.affiliation = affiliation
        self.department = department
        self.enable_letpub = enable_letpub
        self.base_url = "https://pubmed.ncbi.nlm.nih.gov/"
        self.search_url = "https://pubmed.ncbi.nlm.nih.gov/api/papers/search/"
        self.esearch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
        self.efetch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
        
        # 设置日志
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        self.logger = logging.getLogger(__name__)
        
        # 请求头
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        }
        
        # 初始化期刊缓存数据库
        if enable_letpub:
            self._init_journal_cache()
    
    def build_search_query(self, start_year: Optional[int] = None, 
                          end_year: Optional[int] = None) -> str:
        """
        构建PubMed搜索查询
        
        Args:
            start_year: 开始年份
            end_year: 结束年份
            
        Returns:
            PubMed查询字符串
        """
        query_parts = []
        
        # 添加作者条件
        author_query = f'("{self.professor_name}"[Author])'
        query_parts.append(author_query)
        
        # 添加单位限定
        aff_query = f'("{self.affiliation}"[Affiliation])'
        query_parts.append(aff_query)
        
        if self.department:
            dept_query = f'("{self.department}"[Affiliation])'
            query_parts.append(dept_query)
        
        # 添加年份范围
        if start_year and end_year:
            date_query = f'("{start_year}"[Date - Publication] : "{end_year}"[Date - Publication])'
            query_parts.append(date_query)
        elif start_year:
            date_query = f'("{start_year}"[Date - Publication] : "3000"[Date - Publication])'
            query_parts.append(date_query)
        elif end_year:
            date_query = f'("1900"[Date - Publication] : "{end_year}"[Date - Publication])'
            query_parts.append(date_query)
        
        # 组合所有条件
        full_query = " AND ".join(query_parts)
        
        return full_query
    
    def search_pubmed_ids(self, query: str, max_results: int = 100) -> List[str]:
        """
        使用E-Utilities搜索PubMed IDs
        
        Args:
            query: 搜索查询
            max_results: 最大结果数
            
        Returns:
            PubMed ID列表
        """
        params = {
            'db': 'pubmed',
            'term': query,
            'retmax': max_results,
            'retmode': 'json',
            'sort': 'pub_date'
        }
        
        try:
            response = requests.get(self.esearch_url, params=params, headers=self.headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if 'esearchresult' in data and 'idlist' in data['esearchresult']:
                    return data['esearchresult']['idlist']
            else:
                self.logger.warning(f"搜索失败，状态码: {response.status_code}")
                
        except Exception as e:
            self.logger.error(f"搜索异常: {e}")
        
        return []
    
    def fetch_publication_details(self, pmids: List[str]) -> List[Dict]:
        """
        获取文章的详细信息
        
        Args:
            pmids: PubMed ID列表
            
        Returns:
            文章详细信息列表
        """
        if not pmids:
            return []
        
        # 将PMID列表用逗号连接
        id_string = ','.join(pmids)
        
        params = {
            'db': 'pubmed',
            'id': id_string,
            'retmode': 'xml',
            'rettype': 'abstract'
        }
        
        try:
            response = requests.get(self.efetch_url, params=params, headers=self.headers, timeout=30)
            
            if response.status_code == 200:
                return self.parse_pubmed_xml(response.text)
            else:
                self.logger.warning(f"获取详情失败，状态码: {response.status_code}")
                
        except Exception as e:
            self.logger.error(f"获取详情异常: {e}")
        
        return []
    
    def parse_pubmed_xml(self, xml_content: str) -> List[Dict]:
        """
        解析PubMed XML数据
        
        Args:
            xml_content: XML内容
            
        Returns:
            解析后的文章信息列表
        """
        papers = []
        
        try:
            root = ET.fromstring(xml_content)
            
            for article in root.findall('.//PubmedArticle'):
                paper_info = self.extract_paper_info_from_xml(article)
                if paper_info:
                    # 验证通讯作者单位
                    if self.verify_corresponding_author(paper_info):
                        paper_info['is_target_author'] = self.is_target_corresponding_author(paper_info)
                        # 生成NLM引用格式
                        paper_info['nlm_citation'] = self.generate_nlm_citation(paper_info)
                        papers.append(paper_info)
                        
        except ET.ParseError as e:
            self.logger.error(f"XML解析错误: {e}")
        
        return papers
    
    def extract_paper_info_from_xml(self, article_elem: ET.Element) -> Optional[Dict]:
        """
        从XML元素中提取文章信息
        
        Args:
            article_elem: 文章XML元素
            
        Returns:
            文章信息字典
        """
        paper_info = {
            'pmid': '',
            'title': '',
            'authors': [],
            'journal': '',
            'journal_abbrev': '',
            'volume': '',
            'issue': '',
            'pages': '',
            'publication_date': '',
            'year': '',
            'doi': '',
            'abstract': '',
            'affiliations': [],
            'mesh_terms': [],
            'keywords': [],
            'publication_type': [],
            'corresponding_author': None
        }
        
        try:
            # 提取PMID
            pmid_elem = article_elem.find('.//PMID')
            if pmid_elem is not None:
                paper_info['pmid'] = pmid_elem.text
            
            # 提取文章标题
            title_elem = article_elem.find('.//ArticleTitle')
            if title_elem is not None:
                paper_info['title'] = ' '.join(title_elem.itertext())
            
            # 提取期刊信息
            journal_elem = article_elem.find('.//Journal')
            if journal_elem is not None:
                title_elem = journal_elem.find('.//Title')
                if title_elem is not None:
                    paper_info['journal'] = title_elem.text
                
                iso_elem = journal_elem.find('.//ISOAbbreviation')
                if iso_elem is not None:
                    paper_info['journal_abbrev'] = iso_elem.text
            
            # 提取卷期页
            journal_issue = article_elem.find('.//JournalIssue')
            if journal_issue is not None:
                volume_elem = journal_issue.find('.//Volume')
                if volume_elem is not None:
                    paper_info['volume'] = volume_elem.text
                
                issue_elem = journal_issue.find('.//Issue')
                if issue_elem is not None:
                    paper_info['issue'] = issue_elem.text
            
            pagination = article_elem.find('.//Pagination/MedlinePgn')
            if pagination is not None:
                paper_info['pages'] = pagination.text
            
            # 提取发表日期
            pub_date = article_elem.find('.//PubDate')
            if pub_date is not None:
                year_elem = pub_date.find('.//Year')
                month_elem = pub_date.find('.//Month')
                day_elem = pub_date.find('.//Day')
                
                if year_elem is not None:
                    paper_info['year'] = year_elem.text
                    date_parts = [year_elem.text]
                    
                    if month_elem is not None:
                        month = month_elem.text
                        # 转换月份格式
                        month_map = {
                            'Jan': '01', 'Feb': '02', 'Mar': '03', 'Apr': '04',
                            'May': '05', 'Jun': '06', 'Jul': '07', 'Aug': '08',
                            'Sep': '09', 'Oct': '10', 'Nov': '11', 'Dec': '12'
                        }
                        if month in month_map:
                            date_parts.append(month_map[month])
                        elif month.isdigit():
                            date_parts.append(month.zfill(2))
                        else:
                            date_parts.append('01')
                        
                        if day_elem is not None:
                            date_parts.append(day_elem.text.zfill(2))
                    
                    paper_info['publication_date'] = '-'.join(date_parts)
            
            # 提取作者信息
            author_list = article_elem.find('.//AuthorList')
            if author_list is not None:
                authors = author_list.findall('.//Author')
                total_authors = len(authors)
                
                for i, author in enumerate(authors):
                    last_name = author.find('.//LastName')
                    fore_name = author.find('.//ForeName')
                    collective_name = author.find('.//CollectiveName')
                    
                    if last_name is not None and fore_name is not None:
                        author_name = f"{last_name.text} {fore_name.text}"
                    elif last_name is not None:
                        author_name = last_name.text
                    elif collective_name is not None:
                        author_name = collective_name.text
                    else:
                        continue
                    
                    # 获取作者单位
                    affiliations = []
                    aff_elements = author.findall('.//AffiliationInfo/Affiliation')
                    for aff in aff_elements:
                        if aff.text:
                            affiliations.append(aff.text)
                            if aff.text not in paper_info['affiliations']:
                                paper_info['affiliations'].append(aff.text)
                    
                    author_info = {
                        'name': author_name,
                        'affiliations': affiliations,
                        'is_last': (i == total_authors - 1),
                        'is_corresponding': False  # 需要从其他字段判断
                    }
                    paper_info['authors'].append(author_info)
            
            # 提取通讯作者信息（通过分析作者列表和单位）
            self.identify_corresponding_author(paper_info)
            
            # 提取DOI
            article_ids = article_elem.findall('.//ArticleId')
            for article_id in article_ids:
                id_type = article_id.get('IdType')
                if id_type == 'doi':
                    paper_info['doi'] = article_id.text
            
            # 提取摘要
            abstract_text = article_elem.find('.//AbstractText')
            if abstract_text is not None:
                paper_info['abstract'] = ' '.join(abstract_text.itertext())
            
            # 提取MeSH terms
            mesh_headings = article_elem.findall('.//MeshHeading')
            for mesh in mesh_headings:
                descriptor = mesh.find('.//DescriptorName')
                if descriptor is not None and descriptor.text:
                    paper_info['mesh_terms'].append(descriptor.text)
            
            # 提取关键词
            keywords = article_elem.findall('.//Keyword')
            for keyword in keywords:
                if keyword.text:
                    paper_info['keywords'].append(keyword.text)
            
            # 提取出版物类型
            pub_types = article_elem.findall('.//PublicationType')
            for pub_type in pub_types:
                if pub_type.text:
                    paper_info['publication_type'].append(pub_type.text)
            
            return paper_info
            
        except Exception as e:
            self.logger.error(f"解析XML时出错: {e}")
            return None
    
    def identify_corresponding_author(self, paper_info: Dict) -> None:
        """
        识别通讯作者
        
        Args:
            paper_info: 文章信息
        """
        authors = paper_info.get('authors', [])
        
        if not authors:
            return
        
        # 方法1: 查找单位中包含"correspond"相关字段的作者
        for author in authors:
            for aff in author.get('affiliations', []):
                if re.search(r'correspond|电子邮箱|email|e-mail', aff, re.I):
                    paper_info['corresponding_author'] = author['name']
                    author['is_corresponding'] = True
                    return
        
        # 方法2: 查找最后一位作者（通常是通讯作者）
        if authors:
            last_author = authors[-1]
            paper_info['corresponding_author'] = last_author['name']
            last_author['is_corresponding'] = True
    
    def verify_corresponding_author(self, paper_info: Dict) -> bool:
        """
        验证通讯作者单位是否符合要求
        
        Args:
            paper_info: 文章信息
            
        Returns:
            是否符合要求
        """
        # 获取通讯作者
        corr_author = paper_info.get('corresponding_author')
        if not corr_author:
            return False
        
        # 查找通讯作者的单位
        corr_author_affiliations = []
        for author in paper_info.get('authors', []):
            if author['name'] == corr_author:
                corr_author_affiliations = author.get('affiliations', [])
                break
        
        # 验证单位是否包含目标单位
        if corr_author_affiliations:
            for aff in corr_author_affiliations:
                if (self.affiliation.lower() in aff.lower() and 
                    (not self.department or self.department.lower() in aff.lower())):
                    return True
        
        # 如果没有直接找到通讯作者的单位，检查所有单位
        for aff in paper_info.get('affiliations', []):
            if (self.affiliation.lower() in aff.lower() and 
                (not self.department or self.department.lower() in aff.lower())):
                return True
        
        return False
    
    def is_target_corresponding_author(self, paper_info: Dict) -> bool:
        """
        判断是否为目标老师作为通讯作者
        
        Args:
            paper_info: 文章信息
            
        Returns:
            是否为目标老师
        """
        corr_author = paper_info.get('corresponding_author')
        if not corr_author:
            return False
        
        # 处理姓名匹配
        target_name = self.professor_name.lower().replace(' ', '')
        author_name = corr_author.lower().replace(' ', '')
        
        # 简单匹配
        if target_name in author_name or author_name in target_name:
            return True
        
        # 尝试匹配姓氏
        target_parts = target_name.split()
        author_parts = author_name.split()
        
        if target_parts and author_parts:
            # 检查最后一个单词（通常是姓氏）是否匹配
            if target_parts[-1] == author_parts[-1]:
                return True
        
        return False
    
    def generate_nlm_citation(self, paper_info: Dict) -> str:
        """
        生成NLM格式的引用
        
        使用本地解析的数据生成标准NLM格式引用
        
        Args:
            paper_info: 文章信息
            
        Returns:
            NLM格式的引用字符串
        """
        citation_parts = []
        
        # 1. 作者列表
        authors = paper_info.get('authors', [])
        if authors:
            author_names = []
            for author in authors[:6]:  # NLM格式通常列出前6位作者
                # 作者名格式是 "LastName ForeName"
                name = author.get('name', '')
                name_parts = name.split()
                if len(name_parts) >= 2:
                    # NLM格式: LastName ForeNameInitials
                    last_name = name_parts[0]  # 姓氏是第一个词
                    first_initials = ''.join([p[0] for p in name_parts[1:] if p])  # 后面部分取首字母
                    author_names.append(f"{last_name} {first_initials}")
                else:
                    author_names.append(name)
            
            if len(authors) > 6:
                author_str = ', '.join(author_names) + ', et al.'
            else:
                author_str = ', '.join(author_names)
            
            citation_parts.append(author_str)
        
        # 2. 文章标题
        title = paper_info.get('title', '')
        if title:
            # 移除标题末尾的句号
            if title.endswith('.'):
                title = title[:-1]
            citation_parts.append(title)
        
        # 3. 期刊名称（使用全称）
        journal = paper_info.get('journal', '')
        if journal:
            citation_parts.append(journal)
        
        # 4. 出版日期
        pub_date = paper_info.get('publication_date', '')
        if pub_date:
            date_match = re.match(r'(\d{4})-?(\d{2})?-?(\d{2})?', pub_date)
            if date_match:
                year = date_match.group(1)
                month = date_match.group(2)
                day = date_match.group(3)
                
                date_str = year
                if month:
                    # 转换月份数字为缩写
                    month_abbr = {
                        '01': 'Jan', '02': 'Feb', '03': 'Mar', '04': 'Apr',
                        '05': 'May', '06': 'Jun', '07': 'Jul', '08': 'Aug',
                        '09': 'Sep', '10': 'Oct', '11': 'Nov', '12': 'Dec'
                    }
                    month_name = month_abbr.get(month, month)
                    date_str = f"{year} {month_name}"
                    if day:
                        date_str += f" {day}"
                citation_parts.append(date_str)
        
        # 5. 页码（如果有）
        pages = paper_info.get('pages', '')
        if pages:
            citation_parts.append(pages)
        
        # 6. DOI
        doi = paper_info.get('doi', '')
        if doi:
            citation_parts.append(f"doi: {doi}")
        
        # 7. PMID
        pmid = paper_info.get('pmid', '')
        if pmid:
            citation_parts.append(f"PMID: {pmid}")
        
        # 组合所有部分
        citation = '. '.join(citation_parts)
        
        # 确保以句号结尾
        if not citation.endswith('.'):
            citation += '.'
        
        return citation
    
    def search_publications(self, start_year: Optional[int] = None, 
                           end_year: Optional[int] = None,
                           max_results: int = 100) -> List[Dict]:
        """
        搜索文章
        
        Args:
            start_year: 开始年份
            end_year: 结束年份
            max_results: 最大结果数
            
        Returns:
            文章列表
        """
        query = self.build_search_query(start_year, end_year)
        self.logger.info(f"搜索查询: {query}")
        
        # 第一步：获取PMID列表
        pmids = self.search_pubmed_ids(query, max_results)
        self.logger.info(f"找到 {len(pmids)} 篇相关文章")
        
        if not pmids:
            return []
        
        # 第二步：分批获取详细信息
        all_papers = []
        batch_size = 50
        
        for i in range(0, len(pmids), batch_size):
            batch_pmids = pmids[i:i+batch_size]
            self.logger.info(f"获取第 {i//batch_size + 1} 批文章详情 ({len(batch_pmids)} 篇)")
            
            papers = self.fetch_publication_details(batch_pmids)
            all_papers.extend(papers)
            
            # 添加延迟，避免请求过快
            time.sleep(1)
        
        self.logger.info(f"最终获取到 {len(all_papers)} 篇有效文章")
        return all_papers
    
    def get_publication_stats(self, papers: List[Dict]) -> Dict:
        """
        统计文章发表情况
        
        Args:
            papers: 文章列表
            
        Returns:
            统计信息
        """
        stats = {
            'total_papers': len(papers),
            'target_author_papers': 0,
            'years': {},
            'journals': {},
            'journal_abbrevs': {},
            'authors_stats': {},
            'publication_types': {},
            'papers_list': [],  # 通讯作者文章列表
            'all_papers_list': []  # 所有文章列表（包括非通讯作者）
        }
        
        # 如果启用了LetPub，批量查询期刊信息
        journal_info_map = {}
        if self.enable_letpub and papers:
            self.logger.info("正在批量查询期刊IF和JCR信息...")
            journal_info_map = self.batch_query_journal_info(papers)
        
        for paper in papers:
            # 为所有文章生成条目（用于"总文章"sheet）
            all_paper_entry = self._create_paper_entry(paper, journal_info_map)
            stats['all_papers_list'].append(all_paper_entry)
            
            # 统计目标老师文章数
            if paper.get('is_target_author', False):
                stats['target_author_papers'] += 1
                
                # 按年份统计
                year = paper.get('year', '')
                if year:
                    stats['years'][year] = stats['years'].get(year, 0) + 1
                
                # 按期刊统计
                journal = paper.get('journal', 'Unknown')
                stats['journals'][journal] = stats['journals'].get(journal, 0) + 1
                
                journal_abbrev = paper.get('journal_abbrev', '')
                if journal_abbrev:
                    stats['journal_abbrevs'][journal_abbrev] = stats['journal_abbrevs'].get(journal_abbrev, 0) + 1
                
                # 按出版物类型统计
                for pub_type in paper.get('publication_type', []):
                    stats['publication_types'][pub_type] = stats['publication_types'].get(pub_type, 0) + 1
                
                # 添加到通讯作者论文列表
                stats['papers_list'].append(all_paper_entry)
        
        return stats
    
    def _create_paper_entry(self, paper: Dict, journal_info_map: Dict) -> Dict:
        """
        创建论文条目（用于Excel导出）
        
        Args:
            paper: 文章信息
            journal_info_map: 期刊信息映射
            
        Returns:
            论文条目字典
        """
        # 判断文章类型 (Article 或 Review)
        article_type = self._determine_article_type(paper.get('publication_type', []))
        
        # 判断是否为国际合作文章
        is_international, foreign_institutions = self._check_international_collaboration(paper)
        
        # 生成发表年份及卷(期)数格式
        year_volume_issue = self._format_year_volume_issue(paper)
        
        # 生成发表年月
        pub_year_month = self._format_year_month(paper)
        
        # 生成论文完整信息 (NLM格式)
        full_citation = paper.get('nlm_citation', '')
                        
        # 获取期刊信息（从LetPub或缓存）
        journal_name = paper.get('journal', '')
        journal_info = journal_info_map.get(journal_name, {})
                        
        # 返回论文条目 - 按照要求的字段顺序
        return {
            'article_type': article_type,  # 文章类型
            'title': paper.get('title', ''),  # 论文题目
            'full_citation': full_citation,  # 论文完整信息
            'journal': journal_name,  # 期刊（全称）
            'journal_indexing': 'SCI',  # 期刊收录情况（PubMed的文章都是SCI）
            'is_cns_main': self._is_cns_main_journal(journal_name),  # 是否为CNS主刊
            'is_cns_sub': self._is_cns_sub_journal(journal_name),  # 是否为CNS子刊
            'pub_year_month': pub_year_month,  # 发表年月
            'year_volume_issue': year_volume_issue,  # 发表年份及卷（期）数
            'if_current': journal_info.get('if_current', ''),  # IF（当年）- 从LetPub获取
            'if_5year': journal_info.get('if_5year', ''),  # IF（5年）- 从LetPub获取
            'jcr_quartile': journal_info.get('jcr_quartile', ''),  # JCR分区 - 从LetPub获取
            'consensus_ranking': journal_info.get('consensus_ranking', ''),  # 共识期刊分档
            'is_international': '是' if is_international else '否',  # 是否为国合文章
            'foreign_institutions': foreign_institutions if is_international else '',  # 国外合作机构
            # 保留原有字段供参考
            'journal_abbrev': paper.get('journal_abbrev', ''),
            'year': paper.get('year', ''),
            'volume': paper.get('volume', ''),
            'issue': paper.get('issue', ''),
            'pages': paper.get('pages', ''),
            'doi': paper.get('doi', ''),
            'pmid': paper.get('pmid', ''),
            'corresponding_author': paper.get('corresponding_author', ''),
            'nlm_citation': paper.get('nlm_citation', ''),
            'url': f"https://pubmed.ncbi.nlm.nih.gov/{paper.get('pmid', '')}/",
            'authors': ', '.join([a['name'] for a in paper.get('authors', [])]),
            'publication_types': ', '.join(paper.get('publication_type', []))
        }
    
    def _determine_article_type(self, publication_types: List[str]) -> str:
        """判断文章类型是Article还是Review"""
        pub_type_str = ' '.join(publication_types).lower()
        if 'review' in pub_type_str:
            return 'Review'
        elif 'article' in pub_type_str or 'journal article' in pub_type_str:
            return 'Article'
        else:
            return 'Article'  # 默认为Article
    
    def _is_cns_main_journal(self, journal: str) -> str:
        """判断是否为CNS主刊 (Cell, Nature, Science)"""
        cns_main = ['cell', 'nature', 'science']
        journal_lower = journal.lower()
        for cns in cns_main:
            if cns in journal_lower:
                # 排除子刊（包含特定关键词）
                sub_keywords = ['communications', 'methods', 'protocols', 'reviews', 
                               'immunology', 'medicine', 'neuroscience', 'biotechnology',
                               'cell biology', 'cell research', 'structural',
                               'chemical biology', 'catalysis', 'sustainability']
                is_sub = any(kw in journal_lower for kw in sub_keywords)
                if not is_sub:
                    return '是'
        return '否'
    
    def _is_cns_sub_journal(self, journal: str) -> str:
        """判断是否为CNS子刊"""
        cns_main = ['cell', 'nature', 'science']
        journal_lower = journal.lower()
        for cns in cns_main:
            if cns in journal_lower:
                # 检查是否为子刊
                sub_keywords = ['communications', 'methods', 'protocols', 'reviews', 
                               'immunology', 'medicine', 'neuroscience', 'biotechnology',
                               'cell biology', 'cell research', 'structural',
                               'chemical biology', 'catalysis', 'sustainability',
                               'genetics', 'materials', 'nanotechnology', 'photonics',
                               'physics', 'chemistry', 'climate change', 'ecology',
                               'food', 'aging', 'metabolism', 'microbiology']
                if any(kw in journal_lower for kw in sub_keywords):
                    return '是'
        return '否'
    
    def _check_international_collaboration(self, paper: Dict) -> Tuple[bool, str]:
        """检查是否为国际合作文章"""
        foreign_institutions = []
        china_keywords = ['china', 'chinese', 'beijing', 'shanghai', 'zhejiang', 
                         'university', 'hospital', 'academy', 'institute']
        
        for author in paper.get('authors', []):
            for aff in author.get('affiliations', []):
                aff_lower = aff.lower()
                # 如果单位不包含中国相关关键词，可能是国外机构
                if not any(kw in aff_lower for kw in ['china', 'chinese', 'pr china', 'peoples republic of china']):
                    # 检查是否包含国外常见国家/地区名称
                    foreign_keywords = ['usa', 'united states', 'uk', 'united kingdom', 
                                       'germany', 'france', 'japan', 'australia', 'canada',
                                       'switzerland', 'netherlands', 'sweden', 'singapore',
                                       'korea', 'india', 'italy', 'spain', 'austria',
                                       'belgium', 'denmark', 'finland', 'norway']
                    if any(kw in aff_lower for kw in foreign_keywords):
                        if aff not in foreign_institutions:
                            foreign_institutions.append(aff)
        
        is_international = len(foreign_institutions) > 0
        return is_international, '; '.join(foreign_institutions[:3])  # 最多显示3个机构
    
    def _format_year_volume_issue(self, paper: Dict) -> str:
        """格式化发表年份及卷(期)数，如：2025, 10(2)"""
        year = paper.get('year', '')
        volume = paper.get('volume', '')
        issue = paper.get('issue', '')
        
        if year and volume:
            if issue:
                return f"{year}, {volume}({issue})"
            else:
                return f"{year}, {volume}"
        elif year:
            return year
        return ''
    
    def _format_year_month(self, paper: Dict) -> str:
        """格式化发表年月"""
        pub_date = paper.get('publication_date', '')
        if pub_date:
            parts = pub_date.split('-')
            if len(parts) >= 2:
                year = parts[0]
                month = parts[1]
                return f"{year}-{month}"
            elif len(parts) == 1:
                return parts[0]
        return paper.get('year', '')
    
    # ==================== LetPub 期刊信息查询补丁 ====================
    
    def _init_journal_cache(self):
        """初始化期刊信息缓存数据库"""
        conn = sqlite3.connect(LETUB_CACHE_DB)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS journal_info (
                journal_name TEXT PRIMARY KEY,
                issn TEXT,
                if_current TEXT,
                if_5year TEXT,
                jcr_quartile TEXT,
                cas_partition TEXT,
                update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()
        self.logger.info("期刊缓存数据库已初始化")
    
    def _get_journal_from_cache(self, journal_name: str) -> Optional[Dict]:
        """从缓存获取期刊信息"""
        conn = sqlite3.connect(LETUB_CACHE_DB)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT if_current, if_5year, jcr_quartile, cas_partition FROM journal_info WHERE journal_name = ?",
            (journal_name,)
        )
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'if_current': result[0] or '',
                'if_5year': result[1] or '',
                'jcr_quartile': result[2] or '',
                'consensus_ranking': result[3] or ''
            }
        return None
    
    def _save_journal_to_cache(self, journal_name: str, info: Dict):
        """保存期刊信息到缓存"""
        conn = sqlite3.connect(LETUB_CACHE_DB)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO journal_info 
            (journal_name, if_current, if_5year, jcr_quartile, cas_partition, update_time)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ''', (
            journal_name,
            info.get('if_current', ''),
            info.get('if_5year', ''),
            info.get('jcr_quartile', ''),
            info.get('consensus_ranking', '')
        ))
        conn.commit()
        conn.close()
    
    def query_letpub_journal_info(self, journal_name: str) -> Dict:
        """
        从LetPub查询期刊信息（IF和JCR分区）
        
        Args:
            journal_name: 期刊名称
            
        Returns:
            包含IF和JCR分区的字典
        """
        # 首先检查缓存
        cached = self._get_journal_from_cache(journal_name)
        if cached and cached.get('if_current'):
            self.logger.info(f"从缓存获取期刊信息: {journal_name}")
            return cached
        
        # 尝试从LetPub获取
        result = {
            'if_current': '',
            'if_5year': '',
            'jcr_quartile': '',
            'consensus_ranking': ''
        }
        
        try:
            # LetPub搜索URL
            search_url = "http://www.letpub.com.cn/index.php?page=journalapp&view=search"
            
            # 准备搜索数据
            data = {
                'searchname': journal_name,
                'searchissn': '',
                'searchfield': '',
                'searchimpactlow': '',
                'searchimpacthigh': '',
                'searchscitype': '',
                'view': 'search'
            }
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                'Content-Type': 'application/x-www-form-urlencoded',
                'Referer': 'http://www.letpub.com.cn/index.php?page=journalapp&view=search',
                'Origin': 'http://www.letpub.com.cn'
            }
            
            self.logger.info(f"正在从LetPub查询期刊: {journal_name}")
            
            response = requests.post(search_url, data=data, headers=headers, timeout=15)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 查找包含期刊详情的链接
                import re
                journal_links = soup.find_all('a', href=re.compile(r'page=journalapp&view=detail'))
                
                if journal_links:
                    # 找到第一个匹配的期刊
                    for link in journal_links:
                        link_text = link.get_text(strip=True)
                        # 跳过非期刊名称的链接（如"文章"）
                        if link_text.lower() in ['文章', '详情', '评论']:
                            continue
                        
                        # 检查期刊名称是否匹配
                        if journal_name.lower() in link_text.lower() or link_text.lower() in journal_name.lower():
                            # 查找父行
                            parent_row = link.find_parent('tr')
                            if parent_row:
                                cells = parent_row.find_all('td')
                                if len(cells) >= 5:
                                    # 单元格 3 包含 IF 信息
                                    if_cell = cells[3]
                                    if_text = if_cell.get_text(strip=True)
                                    
                                    # 提取 IF 值 (格式: "IF: 64.8h-index: ...")
                                    if_match = re.search(r'IF:\s*(\d+\.?\d*)', if_text)
                                    if if_match:
                                        result['if_current'] = if_match.group(1)
                                    
                                    # 单元格 4 包含分区信息
                                    quartile_cell = cells[4]
                                    quartile_text = quartile_cell.get_text(strip=True)
                                    
                                    # 提取分区 (格式: "1区" 或 "2区" 等)
                                    quartile_match = re.search(r'([1-4])区', quartile_text)
                                    if quartile_match:
                                        result['jcr_quartile'] = f"Q{quartile_match.group(1)}"
                                    
                                    # 尝试获取中科院分区作为共识分档
                                    if '大类' in quartile_text:
                                        cas_match = re.search(r'大类[:：]\s*([^小]+)', quartile_text)
                                        if cas_match:
                                            result['consensus_ranking'] = cas_match.group(1).strip()
                                    
                                    self.logger.info(f"成功获取期刊信息: {journal_name}, IF={result['if_current']}, JCR={result['jcr_quartile']}")
                                    break
                
                # 保存到缓存
                self._save_journal_to_cache(journal_name, result)
                
        except Exception as e:
            self.logger.warning(f"查询LetPub失败 ({journal_name}): {e}")
        
        return result
    
    def batch_query_journal_info(self, papers: List[Dict]) -> Dict[str, Dict]:
        """
        批量查询期刊信息
        
        Args:
            papers: 文章列表
            
        Returns:
            期刊名称到信息的映射字典
        """
        if not self.enable_letpub:
            return {}
        
        # 提取所有唯一的期刊名称
        journal_names = set()
        for paper in papers:
            journal = paper.get('journal', '')
            if journal:
                journal_names.add(journal)
        
        self.logger.info(f"需要查询 {len(journal_names)} 个期刊的信息")
        
        # 批量查询
        journal_info_map = {}
        for i, journal_name in enumerate(journal_names, 1):
            info = self.query_letpub_journal_info(journal_name)
            journal_info_map[journal_name] = info
            
            # 添加延迟，避免请求过快
            if i < len(journal_names):
                time.sleep(1)
        
        return journal_info_map
    
    def export_to_excel(self, stats: Dict, filename: str = None):
        """
        导出统计结果到Excel
        
        Args:
            stats: 统计信息
            filename: 文件名
        """
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'{self.professor_name}_publications_{timestamp}.xlsx'
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # 1. 总体统计
            summary_data = {
                '指标': ['总文章数', f'{self.professor_name}作为通讯作者文章数'],
                '数量': [stats['total_papers'], stats['target_author_papers']]
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='总体统计', index=False)
            
            # 2. 年度分布
            if stats['years']:
                years_df = pd.DataFrame(list(stats['years'].items()), 
                                       columns=['年份', '文章数'])
                years_df = years_df.sort_values('年份')
                years_df.to_excel(writer, sheet_name='年度分布', index=False)
            
            # 3. 期刊分布
            if stats['journals']:
                journals_df = pd.DataFrame(list(stats['journals'].items()), 
                                          columns=['期刊全称', '文章数'])
                journals_df = journals_df.sort_values('文章数', ascending=False)
                journals_df.to_excel(writer, sheet_name='期刊分布', index=False)
            
            # 4. 期刊缩写分布
            if stats['journal_abbrevs']:
                journal_abbrev_df = pd.DataFrame(list(stats['journal_abbrevs'].items()), 
                                                columns=['期刊缩写', '文章数'])
                journal_abbrev_df = journal_abbrev_df.sort_values('文章数', ascending=False)
                journal_abbrev_df.to_excel(writer, sheet_name='期刊缩写分布', index=False)
            
            # 5. 出版物类型分布
            if stats['publication_types']:
                pubtype_df = pd.DataFrame(list(stats['publication_types'].items()), 
                                         columns=['出版物类型', '文章数'])
                pubtype_df = pubtype_df.sort_values('文章数', ascending=False)
                pubtype_df.to_excel(writer, sheet_name='出版物类型', index=False)
            
            # 定义列顺序和中文表头
            column_order = [
                'article_type',           # 文章类型（Article或Review）
                'title',                  # 论文题目
                'full_citation',          # 论文完整信息
                'journal',                # 期刊（全称）
                'journal_indexing',       # 期刊收录情况
                'is_cns_main',            # 是否为CNS主刊
                'is_cns_sub',             # 是否为CNS子刊
                'pub_year_month',         # 发表年月
                'year_volume_issue',      # 发表年份及卷（期）数
                'if_current',             # IF（当年）
                'if_5year',               # IF（5年）
                'jcr_quartile',           # JCR分区
                'consensus_ranking',      # 共识期刊分档
                'is_international',       # 是否为国合文章
                'foreign_institutions',   # 国外合作机构名称
                # 保留原有字段供参考
                'authors', 'doi', 'pmid', 'corresponding_author', 'url',
                'journal_abbrev', 'year', 'volume', 'issue', 'pages',
                'publication_types'
            ]
            
            column_names = {
                'article_type': '文章类型',
                'title': '论文题目',
                'full_citation': '论文完整信息',
                'journal': '期刊（全称）',
                'journal_indexing': '期刊收录情况（CSSCI、CSCD、SCI、SSCI、EI、A&HCI、其他）',
                'is_cns_main': '是否为CNS主刊',
                'is_cns_sub': '是否为CNS子刊',
                'pub_year_month': '发表年月',
                'year_volume_issue': '发表年份及卷（期）数（如：2025, 10(2)）',
                'if_current': 'IF（当年、从Web of Science查该文献发表的期刊）',
                'if_5year': 'IF（5年、从Web of Science查该文献发表的期刊）',
                'jcr_quartile': 'JCR分区（从Web of Science查该文献发表的期刊为Q1或Q2或Q3）',
                'consensus_ranking': '共识期刊分档',
                'is_international': '是否为国合文章',
                'foreign_institutions': '若为国合文章，请填写具体国外合作机构名称',
                'authors': '作者列表',
                'doi': 'DOI',
                'pmid': 'PMID',
                'corresponding_author': '通讯作者',
                'url': 'PubMed链接',
                'journal_abbrev': '期刊缩写',
                'year': '年份',
                'volume': '卷',
                'issue': '期',
                'pages': '页码',
                'publication_types': 'PubMed出版物类型'
            }
            
            # 6. 总文章列表（包含所有文章，不只是通讯作者）
            if stats['all_papers_list']:
                all_papers_df = pd.DataFrame(stats['all_papers_list'])
                # 按照要求的字段顺序调整列
                existing_columns = [col for col in column_order if col in all_papers_df.columns]
                all_papers_df = all_papers_df[existing_columns]
                # 重命名列为中文表头
                all_papers_df.rename(columns=column_names, inplace=True)
                all_papers_df.to_excel(writer, sheet_name='总文章', index=False)
            
            # 7. 通讯作者文章列表（按照要求的字段顺序）
            if stats['papers_list']:
                papers_df = pd.DataFrame(stats['papers_list'])
                # 按照要求的字段顺序调整列
                existing_columns = [col for col in column_order if col in papers_df.columns]
                papers_df = papers_df[existing_columns]
                # 重命名列为中文表头
                papers_df.rename(columns=column_names, inplace=True)
                papers_df.to_excel(writer, sheet_name='文章列表', index=False)
        
        self.logger.info(f"统计结果已导出到: {filename}")
        return filename
    
    def export_nlm_citations(self, stats: Dict, filename: str = None):
        """
        导出NLM引用格式到文本文件
        
        Args:
            stats: 统计信息
            filename: 文件名
        """
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'{self.professor_name}_nlm_citations_{timestamp}.txt'
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"NLM Citation Format for {self.professor_name}'s Publications\n")
            f.write("="*80 + "\n\n")
            
            for i, paper in enumerate(stats['papers_list'], 1):
                f.write(f"{i}. {paper['nlm_citation']}\n\n")
        
        self.logger.info(f"NLM引用格式已导出到: {filename}")
        return filename
    
    def print_summary(self, stats: Dict):
        """
        打印统计摘要
        
        Args:
            stats: 统计信息
        """
        print("\n" + "="*70)
        print(f"浙江大学 {self.professor_name} 老师通讯作者文章统计")
        print("="*70)
        print(f"总文章数: {stats['total_papers']}")
        print(f"{self.professor_name}作为通讯作者文章数: {stats['target_author_papers']}")
        
        if stats['years']:
            print("\n年度分布:")
            for year, count in sorted(stats['years'].items()):
                print(f"  {year}: {count}篇")
        
        if stats['journals']:
            print("\n主要发表期刊 (前5):")
            sorted_journals = sorted(stats['journals'].items(), 
                                    key=lambda x: x[1], reverse=True)
            for journal, count in sorted_journals[:5]:
                print(f"  {journal}: {count}篇")
        
        if stats['publication_types']:
            print("\n主要出版物类型:")
            sorted_types = sorted(stats['publication_types'].items(), 
                                 key=lambda x: x[1], reverse=True)
            for pub_type, count in sorted_types[:3]:
                print(f"  {pub_type}: {count}篇")
        
        print("\nNLM引用格式示例:")
        if stats['papers_list']:
            print(f"  {stats['papers_list'][0]['nlm_citation']}")
        
        print("\n" + "="*70)


def main():
    """
    主函数 - 使用示例
    """
    # 示例1: 统计王迪老师2019-2024年文章
    print("示例1: 统计王迪老师2019-2024年文章")
    crawler1 = ZJUProfessorPublicationCrawler(
        professor_name="Wang Di",
        affiliation="Zhejiang University",
        department="School of Medicine"
    )
    
    papers1 = crawler1.search_publications(
        start_year=2019,
        end_year=2024,
        max_results=100
    )
    
    stats1 = crawler1.get_publication_stats(papers1)
    crawler1.print_summary(stats1)
    
    # 导出Excel
    excel_file1 = crawler1.export_to_excel(stats1, "wangdi_publications_2019_2024.xlsx")
    
    # 导出NLM引用格式
    nlm_file1 = crawler1.export_nlm_citations(stats1, "wangdi_nlm_citations_2019_2024.txt")
    
    print("\n" + "="*70 + "\n")
    
    # 示例2: 使用中文姓名并指定不同时间范围
    print("示例2: 使用中文姓名统计")
    crawler2 = ZJUProfessorPublicationCrawler(
        professor_name="王迪",
        affiliation="浙江大学",
        department="医学院"
    )
    
    papers2 = crawler2.search_publications(
        start_year=2020,
        end_year=2023,
        max_results=50
    )
    
    stats2 = crawler2.get_publication_stats(papers2)
    crawler2.print_summary(stats2)
    
    # 导出结果
    crawler2.export_to_excel(stats2, "王迪_publications_2020_2023.xlsx")
    crawler2.export_nlm_citations(stats2, "王迪_nlm_citations_2020_2023.txt")


if __name__ == "__main__":
    # 安装依赖库
    # pip install requests beautifulsoup4 pandas openpyxl
    
    main()