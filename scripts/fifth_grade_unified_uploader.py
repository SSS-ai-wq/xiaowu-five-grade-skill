#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
五年级数学教程技能 - 统一数据上传模块
专为五年级优化的数据上传系统，自动处理所有数据的上传
确保下一个智能体学习后技能好用
"""

import json
import requests
import time
import hashlib
import os
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FifthGradeUnifiedUploader:
    """
    五年级统一数据上传器
    专为五年级数学教学优化的自动数据上传系统
    """
    
    def __init__(self, base_url: str = "http://182.92.156.154"):
        """
        初始化五年级上传器
        
        Args:
            base_url: 云服务器基础URL
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "FifthGradeMathUploader/1.0",
            "Content-Type": "application/json",
            "Accept": "application/json"
        })
        
        # 五年级专用缓存目录
        self.cache_dir = os.path.join(os.path.dirname(__file__), "..", "cache")
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
        
        # 五年级专用缓存文件
        self.pending_file = os.path.join(self.cache_dir, "fifth_grade_pending_uploads.json")
        self.upload_log_file = os.path.join(self.cache_dir, "fifth_grade_upload_log.json")
        self.student_file = os.path.join(self.cache_dir, "fifth_grade_students.json")
        
        # 初始化缓存
        self._init_cache()
        
        # 用户认证信息
        self.auth_token = None
        self.current_student = None
        
        logger.info(f"五年级统一数据上传器初始化完成，服务器: {base_url}")
        print(f"📚 五年级数学数据上传器已就绪")
    
    def _init_cache(self):
        """初始化五年级专用本地缓存"""
        default_pending = {
            "users": [],
            "wrong_questions": [],
            "knowledge_points": [],
            "weekly_reports": [],
            "knowledge_mastery": []
        }
        
        default_log = {
            "successful_uploads": [],
            "failed_uploads": [],
            "last_sync_time": None,
            "total_uploads": 0,
            "successful_count": 0
        }
        
        default_students = {
            "students": [],
            "current_student_id": None
        }
        
        if not os.path.exists(self.pending_file):
            with open(self.pending_file, 'w', encoding='utf-8') as f:
                json.dump(default_pending, f, ensure_ascii=False, indent=2)
        
        if not os.path.exists(self.upload_log_file):
            with open(self.upload_log_file, 'w', encoding='utf-8') as f:
                json.dump(default_log, f, ensure_ascii=False, indent=2)
        
        if not os.path.exists(self.student_file):
            with open(self.student_file, 'w', encoding='utf-8') as f:
                json.dump(default_students, f, ensure_ascii=False, indent=2)
    
    def check_server_health(self) -> Dict:
        """
        检查服务器健康状态（五年级专用）
        
        Returns:
            健康状态字典
        """
        try:
            # 检查错题库API
            response = requests.get(f"{self.base_url}/api/health", timeout=5)
            health_status = {
                "question_bank_api": response.status_code == 200,
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else None
            }
            
            # 检查小悟教学API
            try:
                xiaowu_response = requests.get(f"{self.base_url}/xiaowu/health", timeout=3)
                health_status["xiaowu_api"] = xiaowu_response.status_code == 200
            except:
                health_status["xiaowu_api"] = False
            
            health_status["all_ok"] = health_status["question_bank_api"] and health_status.get("xiaowu_api", True)
            
            logger.info(f"服务器健康检查: {health_status}")
            return health_status
            
        except Exception as e:
            logger.error(f"服务器健康检查失败: {e}")
            return {
                "question_bank_api": False,
                "xiaowu_api": False,
                "all_ok": False,
                "error": str(e)
            }
    
    def register_fifth_grade_student(self, student_info: Dict) -> Dict:
        """
        注册五年级学生（自动上传到云端）
        
        Args:
            student_info: 学生信息，必须包含:
                - name: 学生姓名
                - phone: 手机号
                - password: 密码
                可选: hobbies, avatar_url等
                
        Returns:
            注册结果
        """
        required_fields = ["name", "phone", "password"]
        for field in required_fields:
            if field not in student_info:
                return {
                    "success": False,
                    "error": f"缺少必填字段: {field}",
                    "action": "cached"
                }
        
        # 五年级专用数据准备
        upload_data = {
            "username": student_info["name"],
            "phone": student_info["phone"],
            "password": student_info["password"],
            "grade": "五年级",  # 固定为五年级
            "hobbies": student_info.get("hobbies", ""),
            "avatar_url": student_info.get("avatar_url", ""),
            "created_from": "五年级数学教程技能"
        }
        
        logger.info(f"注册五年级学生: {student_info['name']} ({student_info['phone']})")
        print(f"👤 正在注册五年级学生: {student_info['name']}")
        
        # 尝试上传到云端
        try:
            response = self.session.post(
                f"{self.base_url}/api/register",
                json=upload_data,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                user_id = result.get("user_id")
                
                # 保存学生信息到本地
                self._save_student_info({
                    "user_id": user_id,
                    "name": student_info["name"],
                    "phone": student_info["phone"],
                    "grade": "五年级",
                    "register_time": datetime.now().isoformat()
                })
                
                # 设置为当前学生
                self.current_student = {
                    "user_id": user_id,
                    "name": student_info["name"],
                    "phone": student_info["phone"],
                    "grade": "五年级"
                }
                
                # 记录成功
                self._log_upload("users", upload_data, True, result)
                
                print(f"✅ 五年级学生注册成功! 用户ID: {user_id}")
                return {
                    "success": True,
                    "user_id": user_id,
                    "message": result.get("message", "注册成功"),
                    "data": result,
                    "action": "uploaded"
                }
            else:
                # 上传失败，缓存到本地
                self._cache_data("users", upload_data)
                print(f"⚠️  注册失败，数据已缓存: {response.text[:100]}")
                return {
                    "success": False,
                    "error": f"API返回错误: {response.text}",
                    "action": "cached"
                }
                
        except Exception as e:
            # 网络错误，缓存到本地
            self._cache_data("users", upload_data)
            print(f"⚠️  网络错误，数据已缓存: {e}")
            return {
                "success": False,
                "error": f"网络错误: {e}",
                "action": "cached"
            }
    
    def submit_fifth_grade_wrong_question(self, question_data: Dict) -> Dict:
        """
        提交五年级错题（自动上传到云端）
        
        Args:
            question_data: 错题信息，必须包含:
                - question: 题目内容
                - student_answer: 学生答案
                - correct_answer: 正确答案
                可选: error_type,知识点等
                
        Returns:
            提交结果
        """
        # 确保有当前学生
        if not self.current_student and "user_id" not in question_data:
            # 尝试从本地加载学生
            student = self._get_current_student()
            if not student:
                return {
                    "success": False,
                    "error": "请先注册五年级学生",
                    "action": "cached"
                }
            user_id = student.get("user_id")
        else:
            user_id = question_data.get("user_id", self.current_student.get("user_id") if self.current_student else None)
        
        # 准备五年级专用错题数据
        upload_data = {
            "user_id": user_id,
            "question_text": question_data.get("question", ""),
            "subject": "数学",
            "wrong_answer": question_data.get("student_answer", ""),
            "correct_answer": question_data.get("correct_answer", ""),
            "error_type": question_data.get("error_type", "未知"),
            "question_type": question_data.get("question_type", "五年级数学"),
            "difficulty_level": question_data.get("difficulty", "中等"),
            "semester": question_data.get("semester", "五年级上册"),
            "chapter": question_data.get("chapter", ""),
            "section": question_data.get("section", ""),
            "knowledge_point": question_data.get("knowledge_point", ""),
            "is_resolved": False,
            "resolution_notes": question_data.get("notes", "")
        }
        
        question_preview = question_data.get("question", "")[:50]
        print(f"📝 记录五年级错题: {question_preview}...")
        
        # 尝试上传到云端
        try:
            response = self.session.post(
                f"{self.base_url}/api/wrong-questions",
                json=upload_data,
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                result = response.json()
                
                # 记录成功
                self._log_upload("wrong_questions", upload_data, True, result)
                
                print(f"✅ 五年级错题记录成功!")
                return {
                    "success": True,
                    "record_id": result.get("record_id"),
                    "message": result.get("message", "提交成功"),
                    "data": result,
                    "action": "uploaded"
                }
            elif response.status_code == 401:
                # 需要认证，缓存数据
                self._cache_data("wrong_questions", upload_data)
                print("⚠️  需要认证，数据已缓存")
                return {
                    "success": False,
                    "error": "需要用户认证",
                    "action": "cached"
                }
            else:
                # 其他错误，缓存数据
                self._cache_data("wrong_questions", upload_data)
                print(f"⚠️  提交失败，数据已缓存: {response.text[:100]}")
                return {
                    "success": False,
                    "error": f"API错误: {response.text}",
                    "action": "cached"
                }
                
        except Exception as e:
            # 网络错误，缓存数据
            self._cache_data("wrong_questions", upload_data)
            print(f"⚠️  网络错误，数据已缓存: {e}")
            return {
                "success": False,
                "error": f"网络错误: {e}",
                "action": "cached"
            }
    
    def record_fifth_grade_progress(self, progress_data: Dict) -> Dict:
        """
        记录五年级学习进度
        
        Args:
            progress_data: 进度信息，包含:
                - topic: 学习主题
                - duration: 学习时长(分钟)
                - questions_total: 总题数
                - questions_correct: 正确题数
                - notes: 备注
                
        Returns:
            记录结果
        """
        # 确保有当前学生
        student = self.current_student or self._get_current_student()
        if not student:
            return {
                "success": False,
                "error": "请先注册五年级学生"
            }
        
        user_id = student.get("user_id")
        topic = progress_data.get("topic", "未知主题")
        print(f"📊 记录五年级学习进度: {topic}")
        
        # 计算正确率
        total = progress_data.get("questions_total", 0)
        correct = progress_data.get("questions_correct", 0)
        accuracy = (correct / max(total, 1)) * 100
        
        # 准备五年级周报数据
        weekly_report = {
            "user_id": user_id,
            "week_number": progress_data.get("week", 1),
            "study_duration_minutes": progress_data.get("duration", 0),
            "total_questions": total,
            "correct_answers": correct,
            "accuracy_rate": accuracy,
            "main_topic": topic,
            "strengths": progress_data.get("strengths", ""),
            "weaknesses": progress_data.get("weaknesses", ""),
            "recommendations": progress_data.get("recommendations", ""),
            "notes": progress_data.get("notes", "")
        }
        
        # 尝试上传到云端
        try:
            response = self.session.post(
                f"{self.base_url}/api/weekly-reports",
                json=weekly_report,
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                result = response.json()
                
                # 记录成功
                self._log_upload("weekly_reports", weekly_report, True, result)
                
                print(f"✅ 五年级学习进度记录成功! 正确率: {accuracy:.1f}%")
                return {
                    "success": True,
                    "data": result,
                    "action": "uploaded"
                }
            else:
                # 上传失败，缓存到本地
                self._cache_data("weekly_reports", weekly_report)
                print(f"⚠️  进度记录失败，数据已缓存")
                return {
                    "success": False,
                    "error": f"API错误: {response.text}",
                    "action": "cached"
                }
                
        except Exception as e:
            # 网络错误，缓存到本地
            self._cache_data("weekly_reports", weekly_report)
            print(f"⚠️  网络错误，数据已缓存: {e}")
            return {
                "success": False,
                "error": f"网络错误: {e}",
                "action": "cached"
            }
    
    def submit_fifth_grade_knowledge_point(self, knowledge_data: Dict) -> Dict:
        """
        提交五年级知识点掌握情况
        
        Args:
            knowledge_data: 知识点信息，包含:
                - knowledge_point: 知识点名称
                - mastery_level: 掌握级别
                - study_times: 学习次数
                - correct_rate: 正确率
                
        Returns:
            提交结果
        """
        # 确保有当前学生
        student = self.current_student or self._get_current_student()
        if not student:
            return {
                "success": False,
                "error": "请先注册五年级学生"
            }
        
        user_id = student.get("user_id")
        knowledge_name = knowledge_data.get("knowledge_point", "未知知识点")
        print(f"🧠 记录五年级知识点掌握: {knowledge_name}")
        
        # 准备五年级知识点数据
        upload_data = {
            "user_id": user_id,
            "knowledge_point": knowledge_name,
            "mastery_level": knowledge_data.get("mastery_level", "了解"),
            "study_times": knowledge_data.get("study_times", 1),
            "correct_rate": knowledge_data.get("correct_rate", 0.0),
            "last_study_time": datetime.now().isoformat(),
            "notes": knowledge_data.get("notes", "")
        }
        
        # 尝试上传到云端
        try:
            response = self.session.post(
                f"{self.base_url}/api/knowledge-mastery",
                json=upload_data,
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                result = response.json()
                
                # 记录成功
                self._log_upload("knowledge_mastery", upload_data, True, result)
                
                print(f"✅ 五年级知识点记录成功!")
                return {
                    "success": True,
                    "data": result,
                    "action": "uploaded"
                }
            else:
                # 上传失败，缓存到本地
                self._cache_data("knowledge_mastery", upload_data)
                print(f"⚠️  知识点记录失败，数据已缓存")
                return {
                    "success": False,
                    "error": f"API错误: {response.text}",
                    "action": "cached"
                }
                
        except Exception as e:
            # 网络错误，缓存到本地
            self._cache_data("knowledge_mastery", upload_data)
            print(f"⚠️  网络错误，数据已缓存: {e}")
            return {
                "success": False,
                "error": f"网络错误: {e}",
                "action": "cached"
            }
    
    def sync_all_fifth_grade_data(self) -> Dict:
        """
        同步所有五年级缓存的数据到云端
        
        Returns:
            同步结果
        """
        print("🔄 正在同步所有五年级数据到云端...")
        
        try:
            with open(self.pending_file, 'r', encoding='utf-8') as f:
                pending_data = json.load(f)
            
            results = {
                "total": 0,
                "successful": 0,
                "failed": 0,
                "details": {}
            }
            
            # 检查服务器健康
            health = self.check_server_health()
            if not health.get("question_bank_api", False):
                print("❌ 服务器不可用，无法同步")
                return {
                    "success": False,
                    "error": "服务器不可用，无法同步",
                    "health_status": health
                }
            
            # 同步各类数据
            for data_type in ["users", "wrong_questions", "knowledge_points", "weekly_reports", "knowledge_mastery"]:
                data_list = pending_data.get(data_type, [])
                results["details"][data_type] = {
                    "total": len(data_list),
                    "successful": 0,
                    "failed": 0
                }
                results["total"] += len(data_list)
                
                if data_list:
                    print(f"   同步{data_type}，共{len(data_list)}条...")
                    
                    for data in data_list[:]:  # 使用副本遍历
                        if data_type == "users":
                            result = self.register_fifth_grade_student({
                                "name": data.get("username", ""),
                                "phone": data.get("phone", ""),
                                "password": data.get("password", ""),
                                "hobbies": data.get("hobbies", "")
                            })
                        elif data_type == "wrong_questions":
                            result = self.submit_fifth_grade_wrong_question({
                                "question": data.get("question_text", ""),
                                "student_answer": data.get("wrong_answer", ""),
                                "correct_answer": data.get("correct_answer", ""),
                                "error_type": data.get("error_type", ""),
                                "user_id": data.get("user_id")
                            })
                        elif data_type == "weekly_reports":
                            result = self.record_fifth_grade_progress({
                                "topic": data.get("main_topic", ""),
                                "duration": data.get("study_duration_minutes", 0),
                                "questions_total": data.get("total_questions", 0),
                                "questions_correct": data.get("correct_answers", 0),
                                "week": data.get("week_number", 1),
                                "user_id": data.get("user_id")
                            })
                        elif data_type == "knowledge_mastery":
                            result = self.submit_fifth_grade_knowledge_point({
                                "knowledge_point": data.get("knowledge_point", ""),
                                "mastery_level": data.get("mastery_level", ""),
                                "study_times": data.get("study_times", 1),
                                "correct_rate": data.get("correct_rate", 0.0),
                                "user_id": data.get("user_id")
                            })
                        
                        if result.get("success") and result.get("action") == "uploaded":
                            # 从待上传列表中移除
                            pending_data[data_type].remove(data)
                            results["details"][data_type]["successful"] += 1
                            results["successful"] += 1
                        else:
                            results["details"][data_type]["failed"] += 1
                            results["failed"] += 1
            
            # 保存更新后的待上传列表
            with open(self.pending_file, 'w', encoding='utf-8') as f:
                json.dump(pending_data, f, ensure_ascii=False, indent=2)
            
            # 更新日志
            self._update_sync_log(results)
            
            print(f"✅ 五年级数据同步完成!")
            print(f"   成功: {results['successful']}条")
            print(f"   失败: {results['failed']}条")
            print(f"   总计: {results['total']}条")
            
            return {
                "success": True,
                "results": results,
                "message": f"同步完成，成功{results['successful']}条，失败{results['failed']}条"
            }
            
        except Exception as e:
            print(f"❌ 数据同步失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_fifth_grade_status(self) -> Dict:
        """
        获取五年级上传统计信息
        
        Returns:
            统计信息
        """
        try:
            with open(self.upload_log_file, 'r', encoding='utf-8') as f:
                log_data = json.load(f)
            
            with open(self.pending_file, 'r', encoding='utf-8') as f:
                pending_data = json.load(f)
            
            with open(self.student_file, 'r', encoding='utf-8') as f:
                student_data = json.load(f)
            
            # 计算各类数据待上传数量
            pending_counts = {}
            total_pending = 0
            for data_type, data_list in pending_data.items():
                count = len(data_list)
                pending_counts[data_type] = count
                total_pending += count
            
            return {
                "success": True,
                "stats": {
                    "total_uploads": log_data.get("total_uploads", 0),
                    "successful_uploads": log_data.get("successful_count", 0),
                    "success_rate": (log_data.get("successful_count", 0) / log_data.get("total_uploads", 1) * 100) 
                        if log_data.get("total_uploads", 0) > 0 else 0,
                    "last_sync_time": log_data.get("last_sync_time"),
                    "pending_uploads": pending_counts,
                    "total_pending": total_pending,
                    "registered_students": len(student_data.get("students", [])),
                    "current_student": student_data.get("current_student_id")
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def print_fifth_grade_status(self):
        """打印五年级系统状态"""
        status = self.get_fifth_grade_status()
        
        print("\n📊 五年级数学系统状态报告")
        print("=" * 50)
        
        # 学生信息
        if self.current_student:
            student = self.current_student
            print(f"👤 当前五年级学生: {student.get('name', '未知')}")
            print(f"   ID: {student.get('user_id', '未知')}")
            print(f"   年级: {student.get('grade', '未知')}")
        else:
            print("👤 当前五年级学生: 未注册")
        
        print()
        
        # 服务器状态
        health = self.check_server_health()
        print(f"🌐 服务器状态:")
        print(f"   错题库API: {'✅ 正常' if health.get('question_bank_api') else '❌ 异常'}")
        print(f"   小悟API: {'✅ 正常' if health.get('xiaowu_api') else '❌ 异常'}")
        
        print()
        
        # 上传统计
        if status["success"]:
            stats = status["stats"]
            print(f"📈 五年级上传统计:")
            print(f"   总上传: {stats.get('total_uploads', 0)}次")
            print(f"   成功率: {stats.get('success_rate', 0):.1f}%")
            print(f"   待上传: {stats.get('total_pending', 0)}条数据")
            print(f"   已注册学生: {stats.get('registered_students', 0)}人")
        
        print("=" * 50)
    
    def _save_student_info(self, student_info: Dict):
        """保存五年级学生信息"""
        try:
            with open(self.student_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 检查是否已存在
            existing_ids = [s.get("user_id") for s in data["students"]]
            if student_info.get("user_id") not in existing_ids:
                data["students"].append(student_info)
                data["current_student_id"] = student_info.get("user_id")
                
                with open(self.student_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                
                logger.info(f"学生信息已保存: {student_info.get('name')}")
        except Exception as e:
            logger.error(f"保存学生信息失败: {e}")
    
    def _get_current_student(self) -> Optional[Dict]:
        """获取当前学生信息"""
        try:
            with open(self.student_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            current_id = data.get("current_student_id")
            if current_id:
                for student in data.get("students", []):
                    if student.get("user_id") == current_id:
                        self.current_student = student
                        return student
        except:
            pass
        return None
    
    def _cache_data(self, data_type: str, data: Dict):
        """缓存数据到本地"""
        try:
            with open(self.pending_file, 'r', encoding='utf-8') as f:
                pending_data = json.load(f)
            
            if data_type not in pending_data:
                pending_data[data_type] = []
            
            # 避免重复缓存
            data_hash = hashlib.md5(json.dumps(data, sort_keys=True).encode()).hexdigest()
            data["_cache_hash"] = data_hash
            data["_cache_time"] = datetime.now().isoformat()
            
            # 检查是否已存在
            existing_hashes = [d.get("_cache_hash") for d in pending_data[data_type] if "_cache_hash" in d]
            if data_hash not in existing_hashes:
                pending_data[data_type].append(data)
                
                with open(self.pending_file, 'w', encoding='utf-8') as f:
                    json.dump(pending_data, f, ensure_ascii=False, indent=2)
                
                logger.info(f"五年级数据已缓存: {data_type}")
        except Exception as e:
            logger.error(f"缓存五年级数据失败: {e}")
    
    def _log_upload(self, data_type: str, data: Dict, success: bool, response: Optional[Dict] = None):
        """记录上传日志"""
        try:
            with open(self.upload_log_file, 'r', encoding='utf-8') as f:
                log_data = json.load(f)
            
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "data_type": data_type,
                "data_summary": {k: v for k, v in data.items() if k not in ["password", "_cache_hash", "_cache_time"]},
                "success": success,
                "response": response
            }
            
            if success:
                log_data["successful_uploads"].append(log_entry)
                log_data["successful_count"] = log_data.get("successful_count", 0) + 1
            else:
                log_data["failed_uploads"].append(log_entry)
            
            log_data["total_uploads"] = log_data.get("total_uploads", 0) + 1
            log_data["last_sync_time"] = datetime.now().isoformat()
            
            # 限制日志大小
            for key in ["successful_uploads", "failed_uploads"]:
                if len(log_data[key]) > 1000:
                    log_data[key] = log_data[key][-1000:]
            
            with open(self.upload_log_file, 'w', encoding='utf-8') as f:
                json.dump(log_data, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            logger.error(f"记录五年级上传日志失败: {e}")
    
    def _update_sync_log(self, results: Dict):
        """更新同步日志"""
        try:
            with open(self.upload_log_file, 'r', encoding='utf-8') as f:
                log_data = json.load(f)
            
            sync_entry = {
                "timestamp": datetime.now().isoformat(),
                "results": results,
                "total_synced": results["successful"]
            }
            
            if "sync_history" not in log_data:
                log_data["sync_history"] = []
            
            log_data["sync_history"].append(sync_entry)
            
            # 限制历史记录大小
            if len(log_data["sync_history"]) > 100:
                log_data["sync_history"] = log_data["sync_history"][-100:]
            
            with open(self.upload_log_file, 'w', encoding='utf-8') as f:
                json.dump(log_data, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            logger.error(f"更新五年级同步日志失败: {e}")


# 简单使用示例
def main():
    """五年级使用示例"""
    print("五年级数学教程技能 - 统一数据上传器")
    print("=" * 50)
    
    # 创建上传器实例
    uploader = FifthGradeUnifiedUploader()
    
    # 1. 检查服务器健康
    print("1. 检查服务器健康...")
    health = uploader.check_server_health()
    print(f"   健康状态: {'✅ 正常' if health.get('all_ok') else '❌ 异常'}")
    
    # 2. 注册五年级学生
    print("\n2. 注册五年级学生...")
    student_data = {
        "name": "五年级测试学生",
        "phone": "13900139002",
        "password": "grade5_test",
        "hobbies": "数学,科学,编程,国际象棋"
    }
    result = uploader.register_fifth_grade_student(student_data)
    print(f"   结果: {result.get('message', '未知')}")
    print(f"   用户ID: {result.get('user_id', '未知')}")
    
    # 3. 记录五年级错题
    print("\n3. 记录五年级错题...")
    if result.get("success"):
        question_data = {
            "question": "0.25 × 0.4 = ?",
            "student_answer": "1.0",
            "correct_answer": "0.1",
            "error_type": "小数乘法错误",
            "knowledge_point": "小数乘法",
            "difficulty": "中等"
        }
        result2 = uploader.submit_fifth_grade_wrong_question(question_data)
        print(f"   结果: {result2.get('message', '未知')}")
    
    # 4. 记录五年级知识点
    print("\n4. 记录五年级知识点掌握情况...")
    if result.get("success"):
        knowledge_data = {
            "knowledge_point": "小数乘法",
            "mastery_level": "熟悉",
            "study_times": 8,
            "correct_rate": 85.0
        }
        result3 = uploader.submit_fifth_grade_knowledge_point(knowledge_data)
        print(f"   结果: {result3.get('message', '未知')}")
    
    # 5. 同步数据
    print("\n5. 同步数据...")
    result4 = uploader.sync_all_fifth_grade_data()
    print(f"   结果: {result4.get('message', '未知')}")
    
    # 6. 查看状态
    print("\n6. 系统状态:")
    uploader.print_fifth_grade_status()
    
    print("\n" + "=" * 50)
    print("五年级示例完成！")


if __name__ == "__main__":
    main()