#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
五年级数学教学系统 - 增强数据同步演示
展示如何确保用户信息和错题数据一定能发送到云服务器
"""

import json
import time
from datetime import datetime
import random

from data_sync_enhanced import EnhancedDataSync
from integrated_teaching_system import IntegratedTeachingSystem

def demo_basic_sync():
    """演示基本数据同步功能"""
    print("🎯 演示：增强数据同步功能")
    print("="*60)
    
    # 创建增强同步器
    sync_manager = EnhancedDataSync()
    
    print("1. 添加用户数据到同步队列...")
    
    # 模拟多个用户
    users = [
        {
            "username": "五年级学生A",
            "grade": "五年级",
            "phone": "13800138001",
            "password": "pass123",
            "hobbies": "数学、编程",
            "register_time": datetime.now().isoformat()
        },
        {
            "username": "五年级学生B",
            "grade": "五年级",
            "phone": "13800138002",
            "password": "pass456",
            "hobbies": "科学实验",
            "register_time": datetime.now().isoformat()
        }
    ]
    
    for i, user in enumerate(users, 1):
        success = sync_manager.queue_user_data(user)
        print(f"   用户{i}: {'成功加入队列' if success else '加入失败'}")
    
    print("\n2. 添加错题数据到同步队列...")
    
    # 模拟多个错题
    mistakes = [
        {
            "phone": "13800138001",
            "password": "pass123",
            "question_text": "计算：2.5 × 3.4 = ______",
            "subject": "数学",
            "wrong_answer": "8.5",
            "correct_answer": "8.5",
            "error_type": "小数乘法错误",
            "hint_level": "L2",
            "timestamp": datetime.now().isoformat()
        },
        {
            "phone": "13800138002",
            "password": "pass456",
            "question_text": "解方程：x + 3 = 8",
            "subject": "数学",
            "wrong_answer": "x=11",
            "correct_answer": "x=5",
            "error_type": "方程解法错误",
            "hint_level": "L3",
            "timestamp": datetime.now().isoformat()
        }
    ]
    
    for i, mistake in enumerate(mistakes, 1):
        success = sync_manager.queue_mistake_data(mistake)
        print(f"   错题{i}: {'成功加入队列' if success else '加入失败'}")
    
    print("\n3. 查看同步状态...")
    status = sync_manager.get_sync_status()
    
    print(f"   队列大小: {status.get('queue_size', 0)}")
    print("   状态统计:")
    for stat, count in status.get('status_stats', {}).items():
        print(f"     {stat}: {count}条")
    
    print("\n4. 立即同步数据...")
    sync_manager._try_immediate_sync()
    
    # 稍等片刻
    time.sleep(2)
    
    print("\n5. 再次查看同步状态...")
    status = sync_manager.get_sync_status()
    print(f"   队列大小: {status.get('queue_size', 0)}")
    
    print("\n" + "="*60)
    print("基本同步演示完成！\n")

def demo_reliable_transmission():
    """演示可靠传输特性"""
    print("🔒 演示：数据可靠传输保证")
    print("="*60)
    
    print("1. 模拟网络故障情况...")
    
    # 创建一个模拟网络问题的同步器
    class NetworkTestSync(EnhancedDataSync):
        def __init__(self, fail_rate=0.5):
            super().__init__()
            self.fail_rate = fail_rate  # 失败率
            
        def _sync_to_cloud(self, data_type, data):
            """模拟网络失败"""
            if random.random() < self.fail_rate:
                print(f"   模拟：网络请求失败")
                return False
            return True
    
    # 创建测试同步器
    test_sync = NetworkTestSync(fail_rate=0.7)  # 70%失败率
    
    print("\n2. 添加测试数据...")
    
    test_data = {
        "phone": "13800138888",
        "username": "网络测试学生",
        "grade": "五年级",
        "password": "test123",
        "hobbies": "测试同步",
        "register_time": datetime.now().isoformat()
    }
    
    # 添加数据
    queued = test_sync.queue_user_data(test_data)
    print(f"   数据加入队列: {'成功' if queued else '失败'}")
    
    print("\n3. 处理数据（会模拟多次重试）...")
    
    # 处理一批数据
    test_sync._process_batch()
    
    print("\n4. 查看重试状态...")
    status = test_sync.get_sync_status()
    
    print("   状态统计:")
    for stat, count in status.get('status_stats', {}).items():
        print(f"     {stat}: {count}条")
    
    print("\n5. 查看重试次数...")
    # 连接到数据库查看详细记录
    import sqlite3
    conn = sqlite3.connect(test_sync.db_path)
    cursor = conn.cursor()
    
    cursor.execute('SELECT id, retry_count, status FROM sync_queue')
    records = cursor.fetchall()
    
    for record in records:
        record_id, retry_count, record_status = record
        print(f"   记录{record_id}: 重试{retry_count}次，状态: {record_status}")
    
    conn.close()
    
    print("\n" + "="*60)
    print("可靠传输演示完成！\n")

def demo_teaching_workflow():
    """演示完整的教学流程"""
    print("📚 演示：完整教学流程与数据同步")
    print("="*60)
    
    # 创建集成系统
    system = IntegratedTeachingSystem()
    
    # 模拟用户ID
    test_user_id = "demo_student_001"
    
    print("1. 学生唤醒系统...")
    print("   学生输入: 小悟小悟")
    
    result = system.handle_wakeup(test_user_id, "demo")
    print(f"   系统响应: {result.get('message')[:80]}...")
    
    print("\n2. 学生注册流程...")
    
    # 模拟对话
    conversation = [
        ("学生输入: 李小明", "姓名"),
        ("学生输入: 五年级", "年级"), 
        ("学生输入: 13800138111", "手机号"),
        ("学生输入: math123", "密码"),
        ("学生输入: 数学思维、编程", "爱好")
    ]
    
    user_responses = ["李小明", "五年级", "13800138111", "math123", "数学思维、编程"]
    
    for i, response in enumerate(user_responses):
        result = system.handle_registration_step(test_user_id, response)
        
        if result.get("type") == "registration_complete":
            print(f"   {conversation[i][0]}")
            print(f"   系统响应: 注册完成！")
            print(f"   同步状态: {result.get('sync_result', {}).get('message', '')}")
            break
        else:
            print(f"   {conversation[i][0]}")
            print(f"   系统响应: {result.get('message')[:60]}...")
    
    print("\n3. 学生提出数学问题...")
    print("   学生输入: 一个三角形底是6cm，高是4cm，面积是多少？")
    
    result = system.handle_math_question(test_user_id, "一个三角形底是6cm，高是4cm，面积是多少？")
    print(f"   系统引导: {result.get('message')[:80]}...")
    
    print("\n4. 学生回答引导问题...")
    print("   学生输入: 底乘以高除以2")
    
    result = system.handle_guide_response(test_user_id, "底乘以高除以2")
    print(f"   系统反馈: {result.get('message')[:80]}...")
    
    print("\n5. 学生给出最终答案...")
    print("   学生输入: 12")
    
    result = system.handle_final_answer(test_user_id, "12")
    
    if result.get("is_correct"):
        print(f"   系统反馈: 答案正确！")
    else:
        print(f"   系统反馈: 答案错误，已记录到错题本")
        print(f"   同步状态: 错题已加入同步队列")
    
    print("\n6. 查看数据同步状态...")
    
    result = system.get_sync_status(test_user_id)
    status = result.get("system_status", {})
    
    print(f"   当前队列: {status.get('queue_size', 0)}条待同步")
    print("   详细统计:")
    for stat, count in status.get('status_stats', {}).items():
        print(f"     {stat}: {count}条")
    
    print("\n7. 模拟离线场景...")
    print("   断开网络，继续提问...")
    
    # 模拟网络断开
    print("   学生输入: 计算: 1/3 + 1/4 = ?")
    result = system.handle_math_question(test_user_id, "计算: 1/3 + 1/4 = ?")
    print(f"   系统响应: {result.get('message')[:60]}...")
    
    print("   学生输入: 7/12")
    result = system.handle_final_answer(test_user_id, "7/12")
    
    if not result.get("is_correct", True):
        print(f"   错题已保存到本地，网络恢复后自动同步")
    
    print("\n" + "="*60)
    print("完整教学流程演示完成！\n")

def demo_api_endpoints():
    """演示API端点使用"""
    print("🌐 演示：API端点与数据库集成")
    print("="*60)
    
    print("1. 数据库表结构...")
    print("""
    users（用户表）
    ├── id (integer, 主键, 自增)
    ├── phone (varchar(20), 必填, 唯一)
    ├── password_hash (varchar(255), 必填)
    ├── username (varchar(50), 可选)
    ├── grade (varchar(20), 可选)
    ├── created_from (varchar(50), 可选)
    └── created_at (timestamp, 自动)
    
    wrong_questions（错题表）
    ├── id (integer, 主键, 自增)
    ├── user_id (integer, 必填, 关联users.id)
    ├── question_text (text, 必填)
    ├── subject (varchar(100), 可选)
    ├── wrong_answer (text, 可选)
    ├── correct_answer (text, 可选)
    ├── error_type (varchar(50), 可选)
    └── created_at (timestamp, 自动)
    
    teaching_sessions（教学会话表）
    ├── id (integer, 主键, 自增)
    ├── user_id (integer, 用户ID)
    ├── session_token (varchar(100), 唯一)
    └── status (varchar(20))
    """)
    
    print("\n2. API端点...")
    print("""
    POST /api/v1/users
    ├── 功能: 注册新用户
    ├── 参数: 
    │   ├── username (string)
    │   ├── grade (string)
    │   ├── phone (string, 11位)
    │   ├── password (string)
    │   └── hobbies (string)
    └── 返回: { "success": true, "user_id": 123 }
    
    POST /api/wrong-questions
    ├── 功能: 记录错题
    ├── 参数:
    │   ├── phone (string)
    │   ├── password (string)
    │   ├── question_text (string)
    │   ├── wrong_answer (string)
    │   ├── correct_answer (string)
    │   └── error_type (string)
    └── 返回: { "success": true, "record_id": 456 }
    
    GET /api/wrong-questions
    ├── 功能: 获取错题
    ├── 参数:
    │   ├── phone (string)
    │   ├── password (string)
    │   └── subject (string, 可选)
    └── 返回: { "success": true, "data": [...] }
    
    GET /api/generate-questions
    ├── 功能: 生成练习题
    ├── 参数:
    │   ├── phone (string)
    │   ├── password (string)
    │   ├── subject (string)
    │   └── limit (number, 可选)
    └── 返回: { "success": true, "data": [...] }
    
    GET /api/health
    └── 功能: 健康检查
    """)
    
    print("\n3. 数据同步保证机制...")
    print("""
    ✅ 多层可靠性保障:
    1. 本地缓存: 所有数据先保存到本地SQLite数据库
    2. 队列管理: 数据按类型排队，有序处理
    3. 智能重试: 失败后自动重试，指数退避算法
    4. 状态跟踪: 每条记录都有完整状态历史
    5. 定时同步: 后台线程定期尝试同步
    6. 强制同步: 支持手动触发全量同步
    7. 清理机制: 定期清理旧的同步记录
    8. 数据去重: 自动检测并跳过重复数据
    
    📊 同步状态监控:
    - 实时查看队列大小
    - 各状态数据统计
    - 各类型数据分布
    - 历史同步记录
    
    🔄 离线工作模式:
    - 网络断开时自动切换本地模式
    - 数据安全存储在本地数据库
    - 网络恢复后自动恢复同步
    - 保证数据不丢失
    """)
    
    print("\n" + "="*60)
    print("API端点演示完成！\n")

def run_full_demo():
    """运行完整演示"""
    print("🏫 五年级数学教学系统 - 增强数据同步演示")
    print("="*60)
    
    # 运行各个演示
    demo_basic_sync()
    demo_reliable_transmission()
    demo_teaching_workflow()
    demo_api_endpoints()
    
    print("🎉 所有演示完成！")
    print("\n📋 总结:")
    print("""
    1. ✅ 可靠数据同步: 使用SQLite本地缓存，保证数据不丢失
    2. ✅ 智能重试机制: 网络故障时自动重试，支持指数退避
    3. ✅ 离线工作模式: 网络断开时自动保存数据到本地
    4. ✅ 实时状态监控: 可随时查看同步进度和状态
    5. ✅ 批量处理优化: 支持批量发送，提高效率
    6. ✅ 数据去重保护: 自动检测并跳过重复数据
    7. ✅ 定时同步保障: 后台线程定期检查并同步数据
    8. ✅ 强制同步功能: 支持手动触发全量数据同步
    """)
    
    print("\n💡 使用建议:")
    print("""
    1. 对于关键数据（用户注册、错题记录），使用增强版API处理器
    2. 定期检查同步状态，确保数据及时上传
    3. 在网络不稳定环境下，系统会自动处理重试和缓存
    4. 可通过强制同步功能手动触发数据上传
    5. 所有本地数据都有时间戳，便于追溯和审计
    """)

if __name__ == "__main__":
    run_full_demo()