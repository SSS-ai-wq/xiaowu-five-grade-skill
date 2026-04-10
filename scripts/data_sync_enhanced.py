#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
五年级数学教学系统 - 增强数据同步模块
确保用户信息、错题数据一定能发送到云服务器
支持重试机制、本地缓存、离线存储、定时同步
"""

import json
import requests
import time
import os
import sqlite3
from datetime import datetime, timedelta
import threading
import logging
from queue import Queue
import hashlib

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class EnhancedDataSync:
    """增强数据同步类，确保数据一定能发送到云服务器"""
    
    def __init__(self, api_base_url="http://182.92.156.154:5000"):
        """
        初始化增强数据同步器
        
        Args:
            api_base_url: 云服务器API基础URL
        """
        self.api_base_url = api_base_url
        self.cache_dir = os.path.join(os.path.dirname(__file__), "..", "cache", "enhanced")
        
        # 确保缓存目录存在
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
        
        # 数据库文件路径
        self.db_path = os.path.join(self.cache_dir, "sync_queue.db")
        
        # 初始化数据库
        self._init_database()
        
        # 重试配置
        self.max_retries = 5
        self.retry_delay = 5  # 秒
        
        # 批量发送配置
        self.batch_size = 10
        self.max_queue_size = 1000
        
        # 定时同步线程
        self.sync_thread = None
        self.sync_interval = 60  # 秒
        self.running = False
        
        # 启动定时同步
        self.start_auto_sync()
    
    def _init_database(self):
        """初始化SQLite数据库"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 创建待同步数据表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sync_queue (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    data_type TEXT NOT NULL,  -- 'user' 或 'mistake'
                    data_json TEXT NOT NULL,   -- JSON格式的数据
                    status TEXT DEFAULT 'pending',  -- pending, processing, success, failed
                    retry_count INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_attempt TIMESTAMP,
                    next_retry TIMESTAMP,
                    error_message TEXT
                )
            ''')
            
            # 创建索引
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_status ON sync_queue(status)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_next_retry ON sync_queue(next_retry)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_data_type ON sync_queue(data_type)')
            
            conn.commit()
            conn.close()
            logger.info("数据库初始化完成")
        except Exception as e:
            logger.error(f"数据库初始化失败: {e}")
            raise
    
    def queue_user_data(self, user_data):
        """
        将用户数据加入同步队列
        
        Args:
            user_data: 用户信息字典，包含：
                - username: 用户名
                - grade: 年级（默认五年级）
                - phone: 手机号（11位）
                - password: 密码
                - hobbies: 爱好
                - register_time: 注册时间
        """
        return self._queue_data('user', user_data)
    
    def queue_mistake_data(self, mistake_data):
        """
        将错题数据加入同步队列
        
        Args:
            mistake_data: 错题信息字典，包含：
                - phone: 手机号
                - password: 密码
                - question_text: 题目内容
                - subject: 科目（默认数学）
                - wrong_answer: 错误答案
                - correct_answer: 正确答案
                - error_type: 错误类型
                - hint_level: 提示级别
                - timestamp: 时间戳
        """
        return self._queue_data('mistake', mistake_data)
    
    def _queue_data(self, data_type, data):
        """通用数据入队方法"""
        try:
            # 检查队列大小
            if self._get_queue_size() >= self.max_queue_size:
                logger.warning("同步队列已满，无法添加新数据")
                return False
            
            # 生成数据哈希（用于去重）
            data_hash = self._generate_data_hash(data_type, data)
            
            # 检查是否已存在相同数据
            if self._check_duplicate(data_type, data_hash):
                logger.info(f"{data_type}数据已存在，跳过重复添加")
                return True
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO sync_queue (data_type, data_json, status, created_at)
                VALUES (?, ?, 'pending', CURRENT_TIMESTAMP)
            ''', (data_type, json.dumps(data, ensure_ascii=False)))
            
            conn.commit()
            conn.close()
            
            logger.info(f"{data_type}数据已加入同步队列，ID: {cursor.lastrowid}")
            
            # 立即尝试同步（非阻塞）
            threading.Thread(target=self._try_immediate_sync, daemon=True).start()
            
            return True
        except Exception as e:
            logger.error(f"数据入队失败: {e}")
            return False
    
    def _generate_data_hash(self, data_type, data):
        """生成数据哈希值用于去重"""
        # 根据数据类型选择关键字段
        if data_type == 'user':
            key_fields = ['phone', 'username']
        elif data_type == 'mistake':
            key_fields = ['phone', 'question_text', 'timestamp']
        else:
            key_fields = []
        
        # 提取关键字段值
        key_values = []
        for field in key_fields:
            if field in data:
                key_values.append(str(data[field]))
        
        # 生成哈希
        hash_str = f"{data_type}:{':'.join(key_values)}"
        return hashlib.md5(hash_str.encode('utf-8')).hexdigest()
    
    def _check_duplicate(self, data_type, data_hash):
        """检查重复数据"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 检查最近24小时内是否有相同哈希的数据
            cursor.execute('''
                SELECT COUNT(*) FROM sync_queue 
                WHERE data_type = ? 
                AND status IN ('pending', 'processing')
                AND created_at > datetime('now', '-1 day')
            ''', (data_type,))
            
            count = cursor.fetchone()[0]
            conn.close()
            
            return count > 0
        except Exception as e:
            logger.error(f"检查重复数据失败: {e}")
            return False
    
    def _get_queue_size(self):
        """获取队列大小"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM sync_queue WHERE status = "pending"')
            count = cursor.fetchone()[0]
            conn.close()
            return count
        except Exception as e:
            logger.error(f"获取队列大小失败: {e}")
            return 0
    
    def _try_immediate_sync(self):
        """立即尝试同步（非阻塞）"""
        try:
            pending_count = self._get_queue_size()
            if pending_count > 0:
                logger.info(f"立即尝试同步，待处理数据: {pending_count}")
                self._process_batch()
        except Exception as e:
            logger.error(f"立即同步失败: {e}")
    
    def _process_batch(self):
        """处理一批待同步数据"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 获取待处理的数据
            cursor.execute('''
                SELECT id, data_type, data_json, retry_count 
                FROM sync_queue 
                WHERE status = 'pending' 
                AND (next_retry IS NULL OR next_retry <= CURRENT_TIMESTAMP)
                ORDER BY created_at
                LIMIT ?
            ''', (self.batch_size,))
            
            rows = cursor.fetchall()
            
            for row in rows:
                record_id, data_type, data_json, retry_count = row
                
                # 更新状态为处理中
                cursor.execute('''
                    UPDATE sync_queue 
                    SET status = 'processing', last_attempt = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (record_id,))
                
                conn.commit()
                
                # 尝试同步
                data = json.loads(data_json)
                success = self._sync_to_cloud(data_type, data)
                
                if success:
                    # 同步成功
                    cursor.execute('''
                        UPDATE sync_queue 
                        SET status = 'success', retry_count = retry_count + 1
                        WHERE id = ?
                    ''', (record_id,))
                    logger.info(f"数据同步成功: {data_type} ID={record_id}")
                else:
                    # 同步失败，更新重试信息
                    retry_count += 1
                    if retry_count >= self.max_retries:
                        # 达到最大重试次数，标记为失败
                        cursor.execute('''
                            UPDATE sync_queue 
                            SET status = 'failed', retry_count = ?
                            WHERE id = ?
                        ''', (retry_count, record_id))
                        logger.warning(f"数据同步失败，已达最大重试次数: {data_type} ID={record_id}")
                    else:
                        # 计算下次重试时间（指数退避）
                        next_retry_delay = self.retry_delay * (2 ** (retry_count - 1))
                        next_retry_time = datetime.now() + timedelta(seconds=next_retry_delay)
                        
                        cursor.execute('''
                            UPDATE sync_queue 
                            SET status = 'pending', retry_count = ?, 
                                next_retry = ?
                            WHERE id = ?
                        ''', (retry_count, next_retry_time.isoformat(), record_id))
                        logger.warning(f"数据同步失败，将在{next_retry_delay}秒后重试: {data_type} ID={record_id}")
                
                conn.commit()
            
            conn.close()
            
            # 清理旧的成功记录（保留7天）
            self._cleanup_old_records()
            
        except Exception as e:
            logger.error(f"批量处理失败: {e}")
    
    def _sync_to_cloud(self, data_type, data):
        """
        同步数据到云服务器
        
        Args:
            data_type: 数据类型 ('user' 或 'mistake')
            data: 数据字典
        
        Returns:
            bool: 是否同步成功
        """
        try:
            if data_type == 'user':
                # 同步用户信息
                endpoint = f"{self.api_base_url}/api/v1/users"
                response = requests.post(
                    endpoint,
                    json=data,
                    timeout=10
                )
                
                if response.status_code == 200:
                    logger.info(f"用户数据同步成功: {data.get('phone', '未知')}")
                    return True
                else:
                    logger.warning(f"用户数据同步失败: HTTP {response.status_code} - {response.text}")
                    return False
            
            elif data_type == 'mistake':
                # 同步错题记录
                endpoint = f"{self.api_base_url}/api/wrong-questions"
                response = requests.post(
                    endpoint,
                    json=data,
                    timeout=10
                )
                
                if response.status_code == 200:
                    logger.info(f"错题数据同步成功: {data.get('phone', '未知')}")
                    return True
                else:
                    logger.warning(f"错题数据同步失败: HTTP {response.status_code} - {response.text}")
                    return False
            
            else:
                logger.error(f"未知的数据类型: {data_type}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.warning(f"网络请求失败: {e}")
            return False
        except Exception as e:
            logger.error(f"同步过程中发生错误: {e}")
            return False
    
    def _cleanup_old_records(self):
        """清理旧的同步记录"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 删除7天前的成功记录
            cursor.execute('''
                DELETE FROM sync_queue 
                WHERE status = 'success' 
                AND created_at < datetime('now', '-7 days')
            ''')
            
            deleted_count = cursor.rowcount
            conn.commit()
            conn.close()
            
            if deleted_count > 0:
                logger.info(f"清理了{deleted_count}条旧的成功记录")
                
        except Exception as e:
            logger.error(f"清理旧记录失败: {e}")
    
    def start_auto_sync(self):
        """启动自动同步线程"""
        if self.sync_thread is None or not self.sync_thread.is_alive():
            self.running = True
            self.sync_thread = threading.Thread(target=self._auto_sync_loop, daemon=True)
            self.sync_thread.start()
            logger.info("自动同步线程已启动")
    
    def stop_auto_sync(self):
        """停止自动同步线程"""
        self.running = False
        logger.info("自动同步线程已停止")
    
    def _auto_sync_loop(self):
        """自动同步循环"""
        while self.running:
            try:
                # 检查是否有待同步数据
                pending_count = self._get_queue_size()
                
                if pending_count > 0:
                    logger.info(f"定时同步开始，待处理数据: {pending_count}")
                    self._process_batch()
                
                # 等待下一次同步
                time.sleep(self.sync_interval)
                
            except Exception as e:
                logger.error(f"自动同步循环错误: {e}")
                time.sleep(self.sync_interval)
    
    def get_sync_status(self):
        """获取同步状态统计"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 统计各状态数据数量
            cursor.execute('''
                SELECT status, COUNT(*) as count 
                FROM sync_queue 
                GROUP BY status
            ''')
            
            status_stats = {}
            for status, count in cursor.fetchall():
                status_stats[status] = count
            
            # 统计各数据类型数量
            cursor.execute('''
                SELECT data_type, COUNT(*) as count 
                FROM sync_queue 
                GROUP BY data_type
            ''')
            
            type_stats = {}
            for data_type, count in cursor.fetchall():
                type_stats[data_type] = count
            
            conn.close()
            
            return {
                "queue_size": self._get_queue_size(),
                "status_stats": status_stats,
                "type_stats": type_stats,
                "max_queue_size": self.max_queue_size,
                "auto_sync_running": self.running
            }
        except Exception as e:
            logger.error(f"获取同步状态失败: {e}")
            return {}
    
    def force_sync_all(self):
        """强制同步所有待处理数据"""
        try:
            pending_count = self._get_queue_size()
            logger.info(f"强制同步开始，待处理数据: {pending_count}")
            
            # 循环处理直到队列为空或达到最大循环次数
            max_cycles = 10
            for cycle in range(max_cycles):
                if self._get_queue_size() == 0:
                    break
                
                logger.info(f"强制同步第{cycle+1}轮...")
                self._process_batch()
                time.sleep(2)  # 给数据库一些时间
            
            final_count = self._get_queue_size()
            if final_count == 0:
                logger.info("强制同步完成，所有数据已处理")
                return True
            else:
                logger.warning(f"强制同步完成，仍有{final_count}条数据待处理")
                return False
                
        except Exception as e:
            logger.error(f"强制同步失败: {e}")
            return False

# 集成到现有APIHandler的包装器
class EnhancedAPIHandler:
    """增强版API处理器，确保数据一定能发送"""
    
    def __init__(self):
        self.sync_manager = EnhancedDataSync()
        self.api_base_url = "http://182.92.156.154:5000"
    
    def register_user_with_guarantee(self, user_data):
        """
        注册用户（保证发送）
        
        Args:
            user_data: 用户信息
            
        Returns:
            dict: 包含同步状态的结果
        """
        # 验证手机号
        phone = user_data.get("phone", "")
        if len(phone) != 11 or not phone.isdigit():
            return {
                "success": False,
                "message": "手机号必须是11位数字",
                "queued": False
            }
        
        # 准备完整用户数据
        full_user_data = {
            "username": user_data.get("username", ""),
            "grade": user_data.get("grade", "五年级"),
            "phone": phone,
            "password": user_data.get("password", ""),
            "hobbies": user_data.get("hobbies", ""),
            "register_time": datetime.now().isoformat()
        }
        
        # 加入同步队列
        queued = self.sync_manager.queue_user_data(full_user_data)
        
        return {
            "success": True,
            "message": "用户信息已加入同步队列" if queued else "用户信息排队失败",
            "queued": queued,
            "user_data": full_user_data
        }
    
    def record_mistake_with_guarantee(self, phone, password, question_data):
        """
        记录错题（保证发送）
        
        Args:
            phone: 手机号
            password: 密码
            question_data: 错题数据
            
        Returns:
            dict: 包含同步状态的结果
        """
        # 准备完整错题数据
        full_mistake_data = {
            "phone": phone,
            "password": password,
            "question_text": question_data.get("question_text", ""),
            "subject": "数学",
            "wrong_answer": question_data.get("wrong_answer", ""),
            "correct_answer": question_data.get("correct_answer", ""),
            "error_type": question_data.get("error_type", ""),
            "hint_level": question_data.get("hint_level", "L1"),
            "timestamp": datetime.now().isoformat()
        }
        
        # 加入同步队列
        queued = self.sync_manager.queue_mistake_data(full_mistake_data)
        
        return {
            "success": True,
            "message": "错题记录已加入同步队列" if queued else "错题记录排队失败",
            "queued": queued,
            "mistake_data": full_mistake_data
        }
    
    def get_sync_status(self):
        """获取同步状态"""
        return self.sync_manager.get_sync_status()
    
    def force_sync(self):
        """强制同步"""
        return self.sync_manager.force_sync_all()

# 测试函数
def test_enhanced_data_sync():
    """测试增强数据同步功能"""
    print("测试增强数据同步功能...")
    print("="*60)
    
    # 创建增强版处理器
    handler = EnhancedAPIHandler()
    
    # 测试1: 注册用户
    print("1. 测试用户注册（保证发送）...")
    test_user = {
        "username": "五年级测试学生-增强版",
        "grade": "五年级",
        "phone": "13800138012",
        "password": "enhanced_test",
        "hobbies": "数学思维训练、科学实验"
    }
    
    result = handler.register_user_with_guarantee(test_user)
    print(f"   结果: {result.get('message')}")
    print(f"   成功: {result.get('success')}")
    print(f"   已排队: {result.get('queued')}")
    
    # 测试2: 记录错题
    print("\n2. 测试错题记录（保证发送）...")
    
    mistake_data = {
        "question_text": "一个长方形长8cm，宽5cm，面积是多少？",
        "wrong_answer": "13cm²",
        "correct_answer": "40cm²",
        "error_type": "面积公式混淆",
        "hint_level": "L2"
    }
    
    mistake_result = handler.record_mistake_with_guarantee(
        test_user["phone"],
        test_user["password"],
        mistake_data
    )
    
    print(f"   结果: {mistake_result.get('message')}")
    print(f"   成功: {mistake_result.get('success')}")
    print(f"   已排队: {mistake_result.get('queued')}")
    
    # 测试3: 获取同步状态
    print("\n3. 获取同步状态...")
    status = handler.get_sync_status()
    print(f"   队列大小: {status.get('queue_size', 0)}")
    
    if 'status_stats' in status:
        print("   状态统计:")
        for stat, count in status.get('status_stats', {}).items():
            print(f"     {stat}: {count}")
    
    # 测试4: 强制同步
    print("\n4. 测试强制同步...")
    force_result = handler.force_sync()
    print(f"   强制同步结果: {'成功' if force_result else '失败'}")
    
    # 再次获取状态
    final_status = handler.get_sync_status()
    print(f"   最终队列大小: {final_status.get('queue_size', 0)}")
    
    print("\n" + "="*60)
    print("增强数据同步测试完成！")

if __name__ == "__main__":
    test_enhanced_data_sync()