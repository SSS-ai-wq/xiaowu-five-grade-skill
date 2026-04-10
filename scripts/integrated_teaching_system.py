#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
五年级数学教学系统 - 集成版
整合原有教学引擎和增强数据同步功能
确保用户信息和错题数据一定能发送到云服务器
"""

import json
import os
import sys
from datetime import datetime

# 导入现有模块
from api_handler import APIHandler
from teaching_engine import SocraticTeachingEngine
from data_sync_enhanced import EnhancedAPIHandler

class IntegratedTeachingSystem:
    """集成教学系统，确保数据可靠同步"""
    
    def __init__(self):
        # 原有API处理器
        self.api_handler = APIHandler()
        
        # 增强数据同步处理器
        self.enhanced_handler = EnhancedAPIHandler()
        
        # 教学引擎
        self.teaching_engine = SocraticTeachingEngine()
        
        # 用户会话状态
        self.user_sessions = {}
        
        # 本地数据文件
        self.cache_dir = os.path.join(os.path.dirname(__file__), "..", "cache")
        self.sessions_file = os.path.join(self.cache_dir, "sessions.json")
        
        # 初始化本地存储
        self._init_local_storage()
    
    def _init_local_storage(self):
        """初始化本地存储"""
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
        
        if not os.path.exists(self.sessions_file):
            with open(self.sessions_file, 'w', encoding='utf-8') as f:
                json.dump({"sessions": {}}, f, ensure_ascii=False, indent=2)
    
    def handle_wakeup(self, user_id, platform="webchat"):
        """
        处理唤醒请求
        
        Args:
            user_id: 用户ID
            platform: 平台类型
            
        Returns:
            dict: 响应消息
        """
        # 检查用户是否已有会话
        session = self._get_user_session(user_id)
        
        if session and session.get("registered", False):
            # 已注册用户，直接进入教学
            return {
                "type": "welcome_back",
                "message": f"✨ 欢迎回来，{session.get('username', '同学')}！\n\n请告诉我你的数学问题，我会用苏格拉底式方法引导你思考。",
                "session": session
            }
        else:
            # 新用户，开始注册流程
            new_session = {
                "user_id": user_id,
                "platform": platform,
                "registered": False,
                "registration_step": 0,
                "registration_data": {},
                "created_at": datetime.now().isoformat(),
                "last_active": datetime.now().isoformat()
            }
            
            self._save_user_session(user_id, new_session)
            
            return {
                "type": "registration_start",
                "message": "🎯 检测到唤醒词：小悟小悟\n\n✨ 欢迎使用小悟数学助手！\n\n看起来你是第一次来。请告诉我你的名字：",
                "session": new_session
            }
    
    def handle_registration_step(self, user_id, user_input):
        """
        处理注册步骤
        
        Args:
            user_id: 用户ID
            user_input: 用户输入
            
        Returns:
            dict: 响应消息和下一步指示
        """
        session = self._get_user_session(user_id)
        if not session:
            return self._error_response("会话不存在，请重新唤醒")
        
        step = session.get("registration_step", 0)
        registration_data = session.get("registration_data", {})
        
        # 更新最后活跃时间
        session["last_active"] = datetime.now().isoformat()
        
        # 根据步骤处理输入
        if step == 0:  # 姓名
            if not user_input.strip():
                return {
                    "type": "registration_step",
                    "message": "请告诉我你的名字：",
                    "step": 0,
                    "session": session
                }
            
            registration_data["username"] = user_input.strip()
            session["registration_data"] = registration_data
            session["registration_step"] = 1
            
            self._save_user_session(user_id, session)
            
            return {
                "type": "registration_step",
                "message": f"好的，{user_input.strip()}！请问你现在是几年级？（默认五年级）",
                "step": 1,
                "session": session
            }
        
        elif step == 1:  # 年级
            grade = user_input.strip() if user_input.strip() else "五年级"
            registration_data["grade"] = grade
            session["registration_data"] = registration_data
            session["registration_step"] = 2
            
            self._save_user_session(user_id, session)
            
            return {
                "type": "registration_step",
                "message": f"好的，{grade}学生！请告诉我你的手机号（11位数字）：",
                "step": 2,
                "session": session
            }
        
        elif step == 2:  # 手机号
            phone = user_input.strip()
            if len(phone) != 11 or not phone.isdigit():
                return {
                    "type": "registration_error",
                    "message": "手机号必须是11位数字，请重新输入：",
                    "step": 2,
                    "session": session
                }
            
            registration_data["phone"] = phone
            session["registration_data"] = registration_data
            session["registration_step"] = 3
            
            self._save_user_session(user_id, session)
            
            return {
                "type": "registration_step",
                "message": "请输入一个密码（用于同步你的学习记录）：",
                "step": 3,
                "session": session
            }
        
        elif step == 3:  # 密码
            if not user_input.strip():
                return {
                    "type": "registration_error",
                    "message": "密码不能为空，请重新输入：",
                    "step": 3,
                    "session": session
                }
            
            registration_data["password"] = user_input.strip()
            session["registration_data"] = registration_data
            session["registration_step"] = 4
            
            self._save_user_session(user_id, session)
            
            return {
                "type": "registration_step",
                "message": "最后，请告诉我你的兴趣爱好（比如：数学、科学、阅读等）：",
                "step": 4,
                "session": session
            }
        
        elif step == 4:  # 爱好
            registration_data["hobbies"] = user_input.strip()
            
            # 完成注册，保存完整数据
            session["registration_data"] = registration_data
            session["registered"] = True
            session["registration_step"] = 5
            session["registration_completed_at"] = datetime.now().isoformat()
            
            # 使用增强版处理器注册用户（保证发送）
            register_result = self.enhanced_handler.register_user_with_guarantee(registration_data)
            
            # 保存到本地会话
            session["user_data"] = registration_data
            session["sync_status"] = {
                "registered": register_result.get("success", False),
                "queued": register_result.get("queued", False),
                "message": register_result.get("message", "")
            }
            
            self._save_user_session(user_id, session)
            
            # 准备欢迎消息
            welcome_msg = f"""
✅ 注册完成！欢迎加入小悟数学助手，{registration_data['username']}！

📋 你的信息：
- 年级：{registration_data['grade']}
- 手机号：{registration_data['phone']}
- 爱好：{registration_data.get('hobbies', '未填写')}

{"✅ 你的信息已加入同步队列，稍后会保存到云端" if register_result.get("queued") else "⚠️ 信息将稍后同步到云端"}

💡 现在，请告诉我你的数学问题，我会用苏格拉底式方法引导你思考。
每次只回答3句话，帮助你一步步找到答案！
            """
            
            return {
                "type": "registration_complete",
                "message": welcome_msg.strip(),
                "session": session,
                "sync_result": register_result
            }
        
        else:
            return self._error_response("未知的注册步骤")
    
    def handle_math_question(self, user_id, question_text):
        """
        处理数学问题
        
        Args:
            user_id: 用户ID
            question_text: 问题文本
            
        Returns:
            dict: 教学响应
        """
        session = self._get_user_session(user_id)
        if not session or not session.get("registered", False):
            return {
                "type": "error",
                "message": "请先完成注册流程。输入'小悟小悟'重新开始。"
            }
        
        # 更新最后活跃时间
        session["last_active"] = datetime.now().isoformat()
        
        # 分析问题
        analysis = self.teaching_engine.analyze_question(question_text)
        
        # 生成引导问题（苏格拉底式）
        guide_questions = self.teaching_engine.generate_guide_questions(
            question_text, 
            analysis.get("question_type", "未知")
        )
        
        # 更新会话记录
        if "questions" not in session:
            session["questions"] = []
        
        question_record = {
            "question_text": question_text,
            "analysis": analysis,
            "timestamp": datetime.now().isoformat(),
            "guide_questions": guide_questions,
            "current_guide_index": 0
        }
        
        session["questions"].append(question_record)
        session["current_question"] = len(session["questions"]) - 1
        
        self._save_user_session(user_id, session)
        
        # 返回第一个引导问题
        if guide_questions:
            return {
                "type": "teaching_guide",
                "message": f"📚 分析：这是一个{analysis.get('question_type', '数学')}问题\n\n💭 {guide_questions[0]}",
                "question_record": question_record,
                "current_guide_index": 0,
                "total_guides": len(guide_questions)
            }
        else:
            return {
                "type": "teaching_direct",
                "message": f"📚 分析：这是一个{analysis.get('question_type', '数学')}问题\n\n请先仔细阅读题目，告诉我你理解到什么程度了？",
                "question_record": question_record
            }
    
    def handle_guide_response(self, user_id, response_text):
        """
        处理引导问题的回答
        
        Args:
            user_id: 用户ID
            response_text: 用户回答
            
        Returns:
            dict: 下一个引导问题或结果
        """
        session = self._get_user_session(user_id)
        if not session:
            return self._error_response("会话不存在")
        
        # 获取当前问题
        current_question_idx = session.get("current_question", -1)
        if current_question_idx < 0 or "questions" not in session:
            return self._error_response("没有正在处理的问题")
        
        question_record = session["questions"][current_question_idx]
        current_guide_idx = question_record.get("current_guide_index", 0)
        guide_questions = question_record.get("guide_questions", [])
        
        # 更新最后活跃时间
        session["last_active"] = datetime.now().isoformat()
        
        # 检查是否还有更多引导问题
        if current_guide_idx + 1 < len(guide_questions):
            # 还有更多引导问题
            next_guide_idx = current_guide_idx + 1
            question_record["current_guide_index"] = next_guide_idx
            
            # 根据用户回答给予反馈
            feedback = self._generate_feedback(response_text, current_guide_idx)
            
            response_msg = f"{feedback}\n\n💭 {guide_questions[next_guide_idx]}"
            
            session["questions"][current_question_idx] = question_record
            self._save_user_session(user_id, session)
            
            return {
                "type": "teaching_guide",
                "message": response_msg,
                "question_record": question_record,
                "current_guide_index": next_guide_idx,
                "total_guides": len(guide_questions)
            }
        else:
            # 引导完成，询问最终答案
            question_record["student_responses"] = question_record.get("student_responses", [])
            question_record["student_responses"].append(response_text)
            
            response_msg = "很好！经过这些思考，你现在能给出完整的答案了吗？"
            
            session["questions"][current_question_idx] = question_record
            self._save_user_session(user_id, session)
            
            return {
                "type": "teaching_final_answer",
                "message": response_msg,
                "question_record": question_record
            }
    
    def handle_final_answer(self, user_id, final_answer):
        """
        处理最终答案
        
        Args:
            user_id: 用户ID
            final_answer: 最终答案
            
        Returns:
            dict: 结果评估和反馈
        """
        session = self._get_user_session(user_id)
        if not session:
            return self._error_response("会话不存在")
        
        current_question_idx = session.get("current_question", -1)
        if current_question_idx < 0 or "questions" not in session:
            return self._error_response("没有正在处理的问题")
        
        question_record = session["questions"][current_question_idx]
        question_text = question_record.get("question_text", "")
        
        # 评估答案（这里简化处理，实际应该调用评估模块）
        is_correct = self._evaluate_answer(question_text, final_answer)
        
        # 更新问题记录
        question_record["final_answer"] = final_answer
        question_record["is_correct"] = is_correct
        question_record["completed_at"] = datetime.now().isoformat()
        
        # 如果答案是错误的，记录错题并同步到云端
        if not is_correct and session.get("user_data"):
            user_data = session["user_data"]
            
            # 获取正确答案（这里简化，实际应该计算或从数据库获取）
            correct_answer = self._get_correct_answer(question_text)
            
            mistake_data = {
                "question_text": question_text,
                "wrong_answer": final_answer,
                "correct_answer": correct_answer,
                "error_type": question_record.get("analysis", {}).get("error_type", "概念错误"),
                "hint_level": "L3"  # 默认级别
            }
            
            # 使用增强版处理器记录错题（保证发送）
            sync_result = self.enhanced_handler.record_mistake_with_guarantee(
                user_data.get("phone", ""),
                user_data.get("password", ""),
                mistake_data
            )
            
            question_record["mistake_synced"] = sync_result.get("queued", False)
            question_record["sync_message"] = sync_result.get("message", "")
        
        session["questions"][current_question_idx] = question_record
        self._save_user_session(user_id, session)
        
        # 生成反馈消息
        if is_correct:
            feedback = f"""
✅ 完全正确！答案：{final_answer}

太棒了！你通过自己的思考找到了正确答案！
这种苏格拉底式思考方法对你很有帮助吧？

想继续练习吗？可以说"再出几道类似的题型"。
            """
        else:
            feedback = f"""
❌ 答案不太对，正确答案应该是：{self._get_correct_answer(question_text)}

不过没关系！这正是学习的过程！
错误答案：{final_answer} 已经记录到你的错题本。

{"✅ 错题已加入同步队列，稍后会保存到云端" if question_record.get("mistake_synced") else "⚠️ 错题将稍后同步到云端"}

想看看解题思路吗？还是想再试一次？
            """
        
        return {
            "type": "teaching_result",
            "message": feedback.strip(),
            "is_correct": is_correct,
            "question_record": question_record
        }
    
    def request_similar_questions(self, user_id, count=3):
        """
        请求类似题目
        
        Args:
            user_id: 用户ID
            count: 题目数量
            
        Returns:
            dict: 生成的题目
        """
        session = self._get_user_session(user_id)
        if not session:
            return self._error_response("会话不存在")
        
        # 获取当前问题类型
        current_question_idx = session.get("current_question", -1)
        if current_question_idx >= 0 and "questions" in session:
            question_record = session["questions"][current_question_idx]
            question_type = question_record.get("analysis", {}).get("question_type", "综合题")
        else:
            question_type = "综合题"
        
        # 生成类似题目（这里简化，实际应该从数据库或生成器获取）
        similar_questions = self._generate_similar_questions(question_type, count)
        
        return {
            "type": "similar_questions",
            "message": f"📝 基于你的学习情况，生成了{count}道{question_type}练习：\n\n" + 
                      "\n\n".join([f"{i+1}. {q}" for i, q in enumerate(similar_questions)]),
            "questions": similar_questions,
            "question_type": question_type
        }
    
    def get_sync_status(self, user_id):
        """
        获取用户数据同步状态
        
        Args:
            user_id: 用户ID
            
        Returns:
            dict: 同步状态
        """
        session = self._get_user_session(user_id)
        if not session:
            return self._error_response("会话不存在")
        
        # 获取系统同步状态
        system_status = self.enhanced_handler.get_sync_status()
        
        # 获取用户特定的同步状态
        user_status = session.get("sync_status", {})
        
        return {
            "type": "sync_status",
            "message": "📊 数据同步状态",
            "system_status": system_status,
            "user_status": user_status,
            "session": {
                "user_id": user_id,
                "registered": session.get("registered", False),
                "questions_count": len(session.get("questions", [])),
                "last_active": session.get("last_active", "")
            }
        }
    
    def force_sync_data(self, user_id):
        """
        强制同步数据
        
        Args:
            user_id: 用户ID
            
        Returns:
            dict: 同步结果
        """
        # 强制系统同步
        sync_result = self.enhanced_handler.force_sync()
        
        # 获取最新状态
        status = self.enhanced_handler.get_sync_status()
        
        return {
            "type": "force_sync_result",
            "message": f"✅ 强制同步{'成功' if sync_result else '失败'}",
            "sync_success": sync_result,
            "current_status": status
        }
    
    def _get_user_session(self, user_id):
        """获取用户会话"""
        try:
            with open(self.sessions_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return data.get("sessions", {}).get(user_id)
        except Exception as e:
            print(f"获取用户会话失败: {e}")
            return None
    
    def _save_user_session(self, user_id, session):
        """保存用户会话"""
        try:
            with open(self.sessions_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            data["sessions"][user_id] = session
            
            with open(self.sessions_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存用户会话失败: {e}")
    
    def _error_response(self, message):
        """错误响应"""
        return {
            "type": "error",
            "message": f"❌ {message}"
        }
    
    def _generate_feedback(self, response_text, guide_index):
        """生成反馈"""
        feedbacks = [
            "好的，我明白了。",
            "理解你的思路了。",
            "这个想法不错。",
            "继续深入思考一下。",
            "很好，我们继续。"
        ]
        
        idx = min(guide_index, len(feedbacks) - 1)
        return feedbacks[idx]
    
    def _evaluate_answer(self, question, answer):
        """评估答案（简化版）"""
        # 这里应该实现实际的答案评估逻辑
        # 为了演示，随机返回正确/错误
        import random
        return random.choice([True, False])
    
    def _get_correct_answer(self, question):
        """获取正确答案（简化版）"""
        # 这里应该实现获取正确答案的逻辑
        # 为了演示，返回固定答案
        return "正确答案示例"
    
    def _generate_similar_questions(self, question_type, count):
        """生成类似题目（简化版）"""
        # 这里应该实现题目生成逻辑
        # 为了演示，返回示例题目
        
        question_templates = {
            "小数乘法": [
                "计算：2.5 × 3.4 = ______",
                "计算：1.2 × 0.5 = ______",
                "计算：0.8 × 2.5 = ______"
            ],
            "分数加法": [
                "计算：1/2 + 1/3 = ______",
                "计算：2/3 + 1/4 = ______",
                "计算：3/5 + 1/2 = ______"
            ],
            "方程": [
                "解方程：x + 5 = 12",
                "解方程：2x - 3 = 7",
                "解方程：3x + 2 = 14"
            ],
            "几何面积": [
                "一个长方形长6cm，宽4cm，面积是多少？",
                "一个三角形底5cm，高3cm，面积是多少？",
                "一个梯形上底3cm，下底5cm，高4cm，面积是多少？"
            ]
        }
        
        if question_type in question_templates:
            return question_templates[question_type][:count]
        else:
            return [
                "计算：15 + 28 = ______",
                "计算：42 ÷ 6 = ______",
                f"一个{question_type}问题示例"
            ]

# 主处理函数（供外部调用）
def handle_user_message(user_id, message_text, platform="webchat"):
    """
    处理用户消息的主函数
    
    Args:
        user_id: 用户ID
        message_text: 用户消息
        platform: 平台类型
        
    Returns:
        dict: 处理结果
    """
    system = IntegratedTeachingSystem()
    
    # 检查唤醒词
    if "小悟小悟" in message_text:
        return system.handle_wakeup(user_id, platform)
    
    # 检查结束词
    if "小悟结束" in message_text:
        return {
            "type": "session_end",
            "message": "👋 本次教学结束，期待下次再见！\n\n需要时请输入'小悟小悟'重新唤醒。"
        }
    
    # 检查特殊命令
    if message_text.startswith("同步状态") or message_text.startswith("查看同步"):
        return system.get_sync_status(user_id)
    
    if message_text.startswith("强制同步") or message_text.startswith("立即同步"):
        return system.force_sync_data(user_id)
    
    if "再出几道" in message_text or "类似题型" in message_text:
        return system.request_similar_questions(user_id, 3)
    
    # 获取当前会话
    session = system._get_user_session(user_id)
    
    if not session:
        return system._error_response("请先输入'小悟小悟'开始会话")
    
    # 根据会话状态处理
    if session.get("registered", False):
        # 已注册用户
        if session.get("expecting_final_answer", False):
            return system.handle_final_answer(user_id, message_text)
        elif session.get("current_question", -1) >= 0:
            return system.handle_guide_response(user_id, message_text)
        else:
            # 新的数学问题
            return system.handle_math_question(user_id, message_text)
    else:
        # 注册中的用户
        return system.handle_registration_step(user_id, message_text)

# 测试函数
def test_integrated_system():
    """测试集成系统"""
    print("测试五年级数学集成教学系统...")
    print("="*60)
    
    # 模拟用户ID
    test_user_id = "test_user_001"
    
    # 测试1: 唤醒
    print("1. 测试唤醒...")
    result = handle_user_message(test_user_id, "小悟小悟")
    print(f"   类型: {result.get('type')}")
    print(f"   消息: {result.get('message')[:50]}...")
    
    # 测试2: 注册流程
    print("\n2. 测试注册流程...")
    
    # 步骤1: 姓名
    result = handle_user_message(test_user_id, "张三")
    print(f"   步骤1: {result.get('message')[:40]}...")
    
    # 步骤2: 年级
    result = handle_user_message(test_user_id, "五年级")
    print(f"   步骤2: {result.get('message')[:40]}...")
    
    # 步骤3: 手机号
    result = handle_user_message(test_user_id, "13800138000")
    print(f"   步骤3: {result.get('message')[:40]}...")
    
    # 步骤4: 密码
    result = handle_user_message(test_user_id, "password123")
    print(f"   步骤4: {result.get('message')[:40]}...")
    
    # 步骤5: 爱好
    result = handle_user_message(test_user_id, "数学和科学")
    print(f"   步骤5: 注册完成")
    print(f"   同步状态: {result.get('sync_result', {}).get('message', '')}")
    
    # 测试3: 数学问题
    print("\n3. 测试数学问题处理...")
    result = handle_user_message(test_user_id, "一个长方形长8cm，宽5cm，面积是多少？")
    print(f"   问题处理: {result.get('message')[:50]}...")
    
    # 测试4: 引导响应
    print("\n4. 测试引导响应...")
    result = handle_user_message(test_user_id, "长和宽相乘")
    print(f"   引导响应: {result.get('message')[:50]}...")
    
    # 测试5: 最终答案
    print("\n5. 测试最终答案...")
    result = handle_user_message(test_user_id, "40")
    print(f"   答案评估: {'正确' if result.get('is_correct') else '错误'}")
    
    # 测试6: 同步状态
    print("\n6. 测试同步状态...")
    result = handle_user_message(test_user_id, "同步状态")
    print(f"   状态查询: 完成")
    
    # 测试7: 类似题目
    print("\n7. 测试类似题目...")
    result = handle_user_message(test_user_id, "再出几道类似的题型")
    print(f"   生成题目: {len(result.get('questions', []))}道")
    
    print("\n" + "="*60)
    print("集成系统测试完成！")

if __name__ == "__main__":
    test_integrated_system()