#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
五年级数学自动问题上传器 - 核心模块
专门为五年级数学设计，每次提问自动上传
"""

import requests
import json
import time
import os
from datetime import datetime
from typing import Dict, Any, Optional


class FifthGradeAutoUploader:
    """
    五年级数学自动问题上传器
    智能体友好的接口，专门适配五年级数学知识点
    """
    
    def __init__(self, server_url: str = "http://182.92.156.154"):
        """
        初始化五年级上传器
        """
        self.server_url = server_url.rstrip('/')
        self.cache_dir = self._get_cache_dir()
        
        # 五年级专用测试账号
        self.default_account = {
            "phone": "13800000000",
            "password": "test123",
            "user_id": 33,
            "grade": "五年级"
        }
        
        print(f"五年级数学自动上传器已初始化")
        print(f"服务器: {server_url}")
        print(f"默认账号: {self.default_account['phone']} (ID: {self.default_account['user_id']})")
        
        # 检查服务器状态
        self._check_server()
    
    def _get_cache_dir(self):
        """获取缓存目录"""
        skill_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cache_dir = os.path.join(skill_dir, "cache")
        
        if not os.path.exists(cache_dir):
            os.makedirs(cache_dir)
        
        return cache_dir
    
    def _check_server(self):
        """检查服务器状态"""
        try:
            response = requests.get(f"{self.server_url}/api/health", timeout=5)
            if response.status_code == 200:
                print("服务器连接正常")
            else:
                print(f"服务器响应异常: {response.status_code}")
        except Exception as e:
            print(f"服务器连接失败: {e}")
            print("将使用本地缓存模式")
    
    def upload_fifth_grade_question(self, question: str, user_info: Optional[Dict] = None) -> Dict:
        """
        上传五年级数学问题（智能体主要调用此方法）
        """
        if user_info is None:
            user_info = self.default_account
        
        print(f"[五年级自动上传] 处理提问: {question[:50]}...")
        
        # 1. 提取五年级知识点
        knowledge_point = self._extract_fifth_grade_knowledge(question)
        print(f"  知识点识别: {knowledge_point}")
        
        # 2. 上传到错题数据库
        result = self._upload_to_wrong_questions(question, knowledge_point, user_info)
        
        # 3. 同时尝试上传知识点
        if result.get("success"):
            knowledge_result = self._upload_knowledge_point(question, knowledge_point, user_info)
            result["knowledge_result"] = knowledge_result
        else:
            # 上传失败，缓存数据
            self._cache_question_data(question, knowledge_point, user_info)
        
        return result
    
    def _extract_fifth_grade_knowledge(self, question: str) -> str:
        """
        从问题中智能提取五年级知识点
        """
        question_lower = question.lower()
        
        # 五年级数学知识点识别规则
        knowledge_rules = [
            # 小数乘法
            (["小数乘法", "小数×小数", "小数×整数"], "小数乘法"),
            (["竖式乘法", "小数点对齐"], "小数乘法竖式"),
            
            # 小数除法
            (["小数除法", "小数÷小数", "小数÷整数", "除数是小数"], "小数除法"),
            (["商的近似数", "保留几位小数", "四舍五入"], "商的近似数"),
            (["循环小数", "循环节", "无限小数"], "循环小数"),
            
            # 简易方程
            (["方程", "解方程", "等式的性质", "x="], "简易方程"),
            (["列方程", "设未知数"], "列方程解应用题"),
            
            # 多边形的面积
            (["平行四边形面积", "底×高", "S=ah"], "平行四边形面积"),
            (["三角形面积", "底×高÷2", "S=ah÷2"], "三角形面积"),
            (["梯形面积", "(上底+下底)×高÷2", "S=(a+b)h÷2"], "梯形面积"),
            (["组合图形", "分割法", "添补法"], "组合图形面积"),
            
            # 因数与倍数
            (["因数", "倍数", "公因数", "公倍数"], "因数与倍数"),
            (["质数", "合数", "奇数", "偶数"], "质数合数"),
            (["最大公因数", "最小公倍数", "短除法"], "最大公因数和最小公倍数"),
            
            # 分数的意义和性质
            (["分数意义", "分数单位", "分子分母"], "分数的意义"),
            (["假分数", "带分数", "互化"], "分数互化"),
            (["约分", "通分", "最简分数"], "约分和通分"),
            (["分数小数互化", "分数转小数", "小数转分数"], "分数小数互化"),
            
            # 分数的加法和减法
            (["分数加法", "同分母", "异分母"], "分数的加法"),
            (["分数减法", "分数加减", "混合运算"], "分数的减法和混合运算"),
            
            # 长方体和正方体
            (["长方体", "正方体", "棱长", "顶点", "面"], "长方体和正方体的认识"),
            (["表面积", "棱长总和", "S=2(ab+ah+bh)"], "长方体和正方体的表面积"),
            (["体积", "容积", "V=abh", "立方米", "立方分米"], "长方体和正方体的体积"),
            
            # 图形的运动
            (["旋转", "旋转中心", "旋转方向", "旋转角度"], "图形的旋转"),
            
            # 折线统计图
            (["折线统计图", "折线图", "数据变化"], "折线统计图"),
            
            # 可能性
            (["可能性", "概率", "可能", "一定", "不可能"], "可能性"),
            
            # 综合应用题
            (["归一问题", "归总问题", "每份数"], "归一归总问题"),
            (["行程问题", "速度", "时间", "路程", "相遇"], "行程问题"),
            (["和倍问题", "差倍问题", "和差问题"], "和差倍问题"),
            (["鸡兔同笼", "鸡兔", "头", "脚"], "鸡兔同笼问题"),
            
            # 数量关系
            (["多少", "几", "几个", "还剩", "剩下"], "数量关系"),
            (["一共", "总和", "总共", "合计"], "求和问题"),
            (["平均", "每", "分给", "分成"], "平均分问题"),
            (["比较", "谁多", "谁少", "多多少", "少多少"], "比较问题"),
            (["原来", "现在", "增加", "减少", "变化"], "变化问题")
        ]
        
        for keywords, knowledge in knowledge_rules:
            for keyword in keywords:
                if keyword in question_lower:
                    return knowledge
        
        return "五年级综合应用题"
    
    def _upload_to_wrong_questions(self, question: str, knowledge_point: str, user_info: Dict) -> Dict:
        """上传问题到错题数据库"""
        try:
            data = {
                "phone": user_info["phone"],
                "password": user_info["password"],
                "user_id": user_info.get("user_id", 33),
                "question_text": question,
                "subject": "数学",
                "knowledge_point": knowledge_point,
                "grade": user_info.get("grade", "五年级"),
                "ask_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "wrong_answer": "",
                "correct_answer": "",
                "error_type": "user_question"
            }
            
            response = requests.post(
                f"{self.server_url}/api/wrong-questions",
                json=data,
                timeout=15
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"  错题上传: 成功 (ID: {result.get('mistake_id', '未知')})")
                return {
                    "success": True,
                    "mistake_id": result.get("mistake_id"),
                    "action": "uploaded",
                    "message": "问题上传成功"
                }
            else:
                error_msg = f"API错误: {response.status_code}"
                print(f"  错题上传: 失败 ({error_msg})")
                return {
                    "success": False,
                    "error": error_msg,
                    "action": "cached",
                    "message": "数据已缓存"
                }
                
        except Exception as e:
            error_msg = str(e)
            print(f"  错题上传: 异常 ({error_msg})")
            return {
                "success": False,
                "error": error_msg,
                "action": "cached",
                "message": "网络异常，数据已缓存"
            }
    
    def _upload_knowledge_point(self, question: str, knowledge_point: str, user_info: Dict) -> Dict:
        """上传知识点到知识点数据库"""
        try:
            data = {
                "phone": user_info["phone"],
                "password": user_info["password"],
                "user_id": user_info.get("user_id", 33),
                "knowledge_point": knowledge_point,
                "subject": "数学",
                "grade": user_info.get("grade", "五年级"),
                "related_question": question[:100],
                "mastery_level": 0,
                "practice_count": 1,
                "last_practiced": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # 尝试所有可能的API端点
            endpoints = [
                f"{self.server_url}/api/knowledge-points",
                f"{self.server_url}/api/knowledge_points",
                f"{self.server_url}/api/user-knowledge-mastery",
                f"{self.server_url}/api/knowledge"
            ]
            
            for endpoint in endpoints:
                try:
                    response = requests.post(endpoint, json=data, timeout=5)
                    if response.status_code == 200:
                        result = response.json()
                        print(f"  知识点上传: 成功 ({endpoint.split('/')[-1]})")
                        return {
                            "success": True,
                            "knowledge_id": result.get("id") or result.get("knowledge_id"),
                            "endpoint": endpoint.split('/')[-1],
                            "message": "知识点上传成功"
                        }
                except:
                    continue
            
            # 所有知识点API都失败，使用错题API替代
            print("  知识点API不可用，使用错题API替代")
            alt_data = {
                "phone": user_info["phone"],
                "password": user_info["password"],
                "user_id": user_info.get("user_id", 33),
                "question_text": f"五年级知识点: {knowledge_point}",
                "error_type": "knowledge_point_record",
                "knowledge_point": knowledge_point,
                "grade": "五年级"
            }
            
            response = requests.post(
                f"{self.server_url}/api/wrong-questions",
                json=alt_data,
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"  知识点上传: 成功 (通过错题API)")
                return {
                    "success": True,
                    "alternative": True,
                    "message": "知识点通过错题API记录成功"
                }
            else:
                print(f"  知识点上传: 失败 (所有API都不可用)")
                return {
                    "success": False,
                    "error": "所有知识点API都不可用",
                    "message": "知识点上传失败"
                }
                
        except Exception as e:
            print(f"  知识点上传: 异常 ({e})")
            return {
                "success": False,
                "error": str(e),
                "message": "知识点上传异常"
            }
    
    def _cache_question_data(self, question: str, knowledge_point: str, user_info: Dict):
        """缓存问题数据"""
        cache_file = os.path.join(self.cache_dir, "fifth_grade_pending_questions.json")
        
        if os.path.exists(cache_file):
            with open(cache_file, 'r', encoding='utf-8') as f:
                try:
                    cached_data = json.load(f)
                except:
                    cached_data = []
        else:
            cached_data = []
        
        cache_entry = {
            "question": question,
            "knowledge_point": knowledge_point,
            "user_info": user_info,
            "timestamp": time.time(),
            "cached_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "grade": "五年级"
        }
        
        cached_data.append(cache_entry)
        
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cached_data, f, ensure_ascii=False, indent=2)
        
        print(f"  数据已缓存到: {cache_file}")
    
    def sync_cached_data(self) -> Dict:
        """同步所有缓存的数据"""
        cache_file = os.path.join(self.cache_dir, "fifth_grade_pending_questions.json")
        
        if not os.path.exists(cache_file):
            return {"success": True, "message": "没有缓存数据", "synced": 0}
        
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                cached_data = json.load(f)
            
            print(f"[同步缓存] 发现 {len(cached_data)} 条五年级待上传数据")
            
            successful = []
            failed = []
            
            for i, data in enumerate(cached_data, 1):
                print(f"  处理 {i}/{len(cached_data)}: {data['question'][:30]}...")
                
                result = self.upload_fifth_grade_question(
                    question=data["question"],
                    user_info=data["user_info"]
                )
                
                if result.get("success"):
                    successful.append(data)
                else:
                    failed.append(data)
            
            if failed:
                with open(cache_file, 'w', encoding='utf-8') as f:
                    json.dump(failed, f, ensure_ascii=False, indent=2)
                print(f"  同步完成: 成功 {len(successful)} 条，失败 {len(failed)} 条")
            else:
                os.remove(cache_file)
                print(f"  同步完成: 所有 {len(successful)} 条数据已成功上传")
            
            return {
                "success": True,
                "synced": len(successful),
                "failed": len(failed),
                "total": len(cached_data)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "同步缓存数据失败"
            }
    
    def get_status(self) -> Dict:
        """获取系统状态"""
        status = {
            "server_url": self.server_url,
            "default_account": {
                "phone": self.default_account["phone"],
                "user_id": self.default_account["user_id"],
                "grade": self.default_account["grade"]
            },
            "cache_status": {},
            "server_health": "unknown"
        }
        
        # 检查缓存文件
        cache_file = os.path.join(self.cache_dir, "fifth_grade_pending_questions.json")
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cached_data = json.load(f)
                status["cache_status"]["pending_questions"] = len(cached_data)
            except:
                status["cache_status"]["pending_questions"] = "读取失败"
        else:
            status["cache_status"]["pending_questions"] = 0
        
        # 检查服务器健康
        try:
            response = requests.get(f"{self.server_url}/api/health", timeout=3)
            if response.status_code == 200:
                status["server_health"] = "healthy"
            else:
                status["server_health"] = f"unhealthy ({response.status_code})"
        except:
            status["server_health"] = "unreachable"
        
        return status


# 智能体友好的简化接口
def upload_fifth_grade_question(question: str, user_info: Optional[Dict] = None) -> Dict:
    """智能体友好接口：上传五年级数学问题"""
    uploader = FifthGradeAutoUploader()
    return uploader.upload_fifth_grade_question(question, user_info)


def sync_fifth_grade_data() -> Dict:
    """同步所有五年级缓存数据"""
    uploader = FifthGradeAutoUploader()
    return uploader.sync_cached_data()


def get_fifth_grade_status() -> Dict:
    """获取五年级系统状态"""
    uploader = FifthGradeAutoUploader()
    return uploader.get_status()


# 快速测试函数
if __name__ == "__main__":
    print("=== 五年级数学自动上传器测试 ===")
    
    uploader = FifthGradeAutoUploader()
    
    # 五年级典型问题测试
    test_questions = [
        "3.5 × 2.4 = ?",                          # 小数乘法
        "解方程：2x + 5 = 15",                     # 简易方程
        "平行四边形的底是8cm，高是5cm，面积是多少？",  # 多边形面积
        "什么是质数？哪些数是质数？",                # 因数与倍数
        "计算：1/2 + 1/3 = ?"                     # 分数加法
    ]
    
    for question in test_questions:
        print(f"\n测试问题: {question}")
        result = uploader.upload_fifth_grade_question(question)
        print(f"结果: {'成功' if result.get('success') else '失败'}")
        time.sleep(1)
    
    print("\n测试完成！")