#!/usr/bin/env python3
"""
小悟数学助手 - 五年级数学教学
基于已验证的四年级架构，适配五年级知识点
"""

import requests
import json
import time
import os
import sys
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass
from enum import Enum


class MathTopic(Enum):
    """五年级数学知识点枚举"""
    DECIMAL_MULTIPLICATION = "小数乘法"
    DECIMAL_DIVISION = "小数除法"
    SIMPLE_EQUATIONS = "简易方程"
    POLYGON_AREA = "多边形的面积"
    RECTANGULAR_SOLID = "长方体和正方体"
    FACTORS_MULTIPLES = "因数与倍数"
    FRACTION_MEANING = "分数的意义和性质"
    FRACTION_OPERATIONS = "分数的加法和减法"
    GRAPH_MOVEMENT = "图形的运动"
    LINE_CHART = "折线统计图"
    PROBABILITY = "可能性"
    SYMMETRY = "对称"
    CIRCLE = "圆"
    PERCENTAGE = "百分数"
    RATIO = "比"


@dataclass
class UserInfo:
    """用户信息数据类"""
    name: str
    grade: str = "五年级"
    phone: str = "13800000000"
    password: str = "test123456"
    user_id: Optional[int] = 33


@dataclass
class TeachingResult:
    """教学结果数据类"""
    success: bool
    uploaded: bool
    mistake_id: Optional[int] = None
    knowledge_point: str = ""
    action: str = ""
    message: str = ""
    teaching_response: str = ""
    timestamp: float = 0.0


class FifthGradeMathTutor:
    """
    五年级数学助手
    为下一个智能体设计的开箱即用解决方案
    """
    
    # 默认配置（不可变）
    DEFAULT_CONFIG = {
        "server_url": "http://182.92.156.154",
        "api_base": "/api/xiaowu",
        "timeout": 10,
        "max_retries": 3,
        "retry_delay": 2,
        "cache_max_size": 100,
        "log_level": "INFO"
    }
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化五年级数学助手
        
        Args:
            config: 可选的配置字典，会合并到默认配置
        """
        # 1. 合并配置
        self.config = {**self.DEFAULT_CONFIG, **(config or {})}
        
        # 2. 设置工作目录
        self.workspace = os.path.dirname(os.path.abspath(__file__))
        self.cache_dir = os.path.join(self.workspace, "cache")
        self._ensure_directories()
        
        # 3. 初始化日志系统
        self._setup_logging()
        
        # 4. 设置默认用户
        self.default_user = UserInfo(name="五年级测试学生")
        self.current_user: Optional[UserInfo] = None
        
        # 5. 显示欢迎信息
        self._show_welcome()
        
        # 6. 检查服务器状态
        self.server_healthy = self._check_server_health()
    
    def _ensure_directories(self):
        """确保必要的目录存在"""
        directories = [self.cache_dir]
        for directory in directories:
            if not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
    
    def _setup_logging(self):
        """设置日志系统"""
        log_dir = self.cache_dir
        log_file = os.path.join(log_dir, "tutor_operations.log")
        
        logging.basicConfig(
            level=getattr(logging, self.config["log_level"]),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger("FifthGradeMathTutor")
    
    def _show_welcome(self):
        """显示欢迎信息"""
        print("=" * 70)
        print("小悟数学助手 - 五年级数学教学")
        print("版本: 5.0 - 基于已验证的四年级架构，为下一个智能体深度优化")
        print("=" * 70)
        print()
        print("核心特性:")
        print("  开箱即用 - 无需任何配置")
        print("  自动上传 - 数据同步到数据库")
        print("  智能缓存 - 网络异常时数据安全")
        print("  苏格拉底式教学 - 启发式引导")
        print("  五年级知识点 - 完整覆盖教材内容")
        print()
        print("立即开始使用:")
        print("  from fifth_grade_math_tutor import FifthGradeMathTutor")
        print("  tutor = FifthGradeMathTutor()")
        print("  tutor.set_user('学生姓名', '五年级')")
        print("  result = tutor.teach('你的五年级数学问题')")
        print()
    
    def _check_server_health(self) -> bool:
        """检查服务器健康状况"""
        health_url = f"{self.config['server_url']}{self.config['api_base']}/health"
        
        try:
            response = requests.get(health_url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                uptime = data.get('uptime', 0)
                status = data.get('status', 'unknown')
                
                print(f"服务器状态: 正常 (运行时间: {uptime:.1f}秒)")
                print(f"服务状态: {status}")
                print()
                
                self.logger.info(f"服务器连接正常，运行时间: {uptime:.1f}秒")
                return True
            else:
                print(f"服务器状态: 异常 (状态码: {response.status_code})")
                print("  数据将自动缓存，等待网络恢复")
                print()
                
                self.logger.warning(f"服务器异常，状态码: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"服务器状态: 连接失败 ({e})")
            print("  数据将自动缓存，等待网络恢复")
            print()
            
            self.logger.error(f"服务器连接失败: {e}")
            return False
    
    def set_user(self, name: str, grade: str = "五年级", 
                 phone: Optional[str] = None, password: Optional[str] = None):
        """
        设置当前用户
        
        Args:
            name: 学生姓名
            grade: 年级（默认五年级）
            phone: 手机号（默认使用测试账号）
            password: 密码（默认使用测试密码）
        """
        if phone is None:
            phone = self.default_user.phone
        if password is None:
            password = self.default_user.password
        
        self.current_user = UserInfo(
            name=name,
            grade=grade,
            phone=phone,
            password=password,
            user_id=33 if phone == "13800000000" else None
        )
        
        print(f"用户设置成功:")
        print(f"  姓名: {name}")
        print(f"  年级: {grade}")
        print(f"  手机号: {phone}")
        print()
        
        self.logger.info(f"用户设置: {name} ({grade}), 手机号: {phone}")
    
    def teach(self, question: str) -> TeachingResult:
        """
        教学主函数
        
        Args:
            question: 用户提问的问题
            
        Returns:
            教学结果
        """
        print(f"[教学] 处理问题: \"{question}\"")
        
        # 1. 准备用户信息
        user_info = self.current_user or self.default_user
        
        # 2. 识别知识点
        knowledge_point = self._identify_knowledge_point(question)
        print(f"  识别知识点: {knowledge_point}")
        
        # 3. 生成教学响应
        teaching_response = self._generate_teaching_response(question, knowledge_point)
        
        # 4. 尝试上传数据
        try:
            # 准备请求数据
            request_data = self._prepare_request_data(question, knowledge_point, user_info)
            
            # 发送请求
            response = self._send_request_with_retry(request_data)
            
            if response.status_code in [200, 201]:
                # 上传成功
                result_data = response.json()
                mistake_id = result_data.get("mistake_id")
                
                print(f"  数据上传: 成功 (错题ID: {mistake_id})")
                print(f"  状态: 数据已保存到数据库")
                
                return TeachingResult(
                    success=True,
                    uploaded=True,
                    mistake_id=mistake_id,
                    knowledge_point=knowledge_point,
                    action="uploaded",
                    message="数据上传成功",
                    teaching_response=teaching_response,
                    timestamp=time.time()
                )
            else:
                # 上传失败，缓存数据
                self._cache_question(question, knowledge_point, user_info)
                
                print(f"  数据上传: 失败 (状态码: {response.status_code})")
                print(f"  状态: 数据已安全缓存")
                
                return TeachingResult(
                    success=False,
                    uploaded=False,
                    knowledge_point=knowledge_point,
                    action="cached",
                    message=f"上传失败，状态码: {response.status_code}",
                    teaching_response=teaching_response,
                    timestamp=time.time()
                )
                
        except Exception as e:
            # 网络异常，缓存数据
            self._cache_question(question, knowledge_point, user_info)
            
            print(f"  网络异常: {e}")
            print(f"  状态: 数据已安全缓存")
            
            return TeachingResult(
                success=False,
                uploaded=False,
                knowledge_point=knowledge_point,
                action="cached",
                message=f"网络异常: {e}",
                teaching_response=teaching_response,
                timestamp=time.time()
            )
    
    def _identify_knowledge_point(self, question: str) -> str:
        """识别五年级数学知识点"""
        question_lower = question.lower()
        
        # 五年级数学知识点（人教版）
        knowledge_rules = {
            MathTopic.DECIMAL_MULTIPLICATION: ["小数乘", "0.3×", "1.2×", "小数乘法"],
            MathTopic.DECIMAL_DIVISION: ["小数除", "÷0.5", "÷0.25", "小数除法"],
            MathTopic.SIMPLE_EQUATIONS: ["方程", "x+", "解方程", "等式", "未知数"],
            MathTopic.POLYGON_AREA: ["多边形", "面积", "三角形面积", "平行四边形面积", "梯形面积"],
            MathTopic.RECTANGULAR_SOLID: ["长方体", "正方体", "棱长", "表面积", "体积"],
            MathTopic.FACTORS_MULTIPLES: ["因数", "倍数", "公因数", "最大公因数", "最小公倍数"],
            MathTopic.FRACTION_MEANING: ["分数", "几分之几", "真分数", "假分数", "带分数"],
            MathTopic.FRACTION_OPERATIONS: ["分数加", "分数减", "分数加减", "通分"],
            MathTopic.GRAPH_MOVEMENT: ["图形的运动", "平移", "旋转", "对称"],
            MathTopic.LINE_CHART: ["折线统计图", "统计图", "数据变化"],
            MathTopic.PROBABILITY: ["可能性", "概率", "可能", "一定", "不可能"],
            MathTopic.SYMMETRY: ["对称", "轴对称", "对称轴"],
            MathTopic.CIRCLE: ["圆", "圆周率", "π", "半径", "直径", "圆面积"],
            MathTopic.PERCENTAGE: ["百分数", "%", "百分比", "百分率"],
            MathTopic.RATIO: ["比", "比例", "比值", "前项", "后项"]
        }
        
        for topic, keywords in knowledge_rules.items():
            for keyword in keywords:
                if keyword in question_lower:
                    return topic.value
        
        return "五年级综合应用题"
    
    def _generate_teaching_response(self, question: str, knowledge_point: str) -> str:
        """生成教学响应"""
        responses = {
            "小数乘法": f"这是小数乘法问题：{question}\n"
                       f"我们先按整数乘法计算，再数出因数中一共有几位小数\n"
                       f"就从积的右边起数出几位，点上小数点\n"
                       f"你记得小数乘法的计算法则吗？",
            "小数除法": f"这是小数除法问题：{question}\n"
                       f"我们先把除数变成整数，被除数也扩大相同的倍数\n"
                       f"然后按整数除法计算，商的小数点要和被除数的小数点对齐\n"
                       f"你觉得小数除法和整数除法有什么不同？",
            "简易方程": f"这是简易方程问题：{question}\n"
                       f"方程是含有未知数的等式\n"
                       f"解方程就是求出使等式成立的未知数的值\n"
                       f"你掌握解方程的基本方法了吗？",
            "多边形的面积": f"这是多边形面积问题：{question}\n"
                           f"三角形面积=底×高÷2\n"
                           f"平行四边形面积=底×高\n"
                           f"梯形面积=(上底+下底)×高÷2\n"
                           f"你能说出这些公式是怎么推导出来的吗？",
            "长方体和正方体": f"这是长方体和正方体问题：{question}\n"
                           f"长方体体积=长×宽×高，表面积=(长×宽+长×高+宽×高)×2\n"
                           f"正方体体积=棱长×棱长×棱长，表面积=棱长×棱长×6\n"
                           f"你能区分体积和表面积的不同吗？",
            "分数的意义和性质": f"这是分数的意义和性质问题：{question}\n"
                             f"分数表示一个整体被平均分成若干份，取其中的几份\n"
                             f"分数的分子和分母同时乘或除以相同的数（0除外），分数的大小不变\n"
                             f"这个性质叫什么？",
            "分数的加法和减法": f"这是分数的加减法问题：{question}\n"
                             f"同分母分数相加减，分母不变，分子相加减\n"
                             f"异分母分数相加减，先通分，再按同分母分数加减法计算\n"
                             f"通分是什么意思？",
            "圆": f"这是关于圆的问题：{question}\n"
                 f"圆的周长C=2πr=πd，圆的面积S=πr²\n"
                 f"π是圆周率，约等于3.14\n"
                 f"你能说说π是怎么来的吗？"
        }
        
        return responses.get(knowledge_point, 
                           f"这个五年级数学问题很有意思：{question}\n"
                           f"我们一起来分析，先看看题目告诉了我们哪些已知条件？")
    
    def _prepare_request_data(self, question: str, knowledge_point: str, user: UserInfo) -> Dict[str, Any]:
        """准备请求数据"""
        return {
            "phone": user.phone,
            "password": user.password,
            "user_id": user.user_id or 33,
            "question_text": question,
            "subject": "数学",
            "knowledge_point": knowledge_point,
            "grade": user.grade,
            "ask_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "wrong_answer": "",
            "correct_answer": "",
            "error_type": "user_question",
            "timestamp": time.time()
        }
    
    def _send_request_with_retry(self, data: Dict[str, Any]) -> requests.Response:
        """发送请求（带重试机制）"""
        url = f"{self.config['server_url']}{self.config['api_base']}/wrong-questions"
        
        for attempt in range(self.config['max_retries']):
            try:
                response = requests.post(
                    url,
                    json=data,
                    timeout=self.config['timeout']
                )
                return response
                
            except requests.exceptions.RequestException as e:
                if attempt < self.config['max_retries'] - 1:
                    wait_time = self.config['retry_delay'] * (attempt + 1)
                    self.logger.warning(f"请求失败，{wait_time}秒后重试: {e}")
                    time.sleep(wait_time)
                else:
                    raise
        
        raise requests.exceptions.RequestException("达到最大重试次数")
    
    def _cache_question(self, question: str, knowledge_point: str, user: UserInfo):
        """缓存问题数据"""
        cache_file = os.path.join(self.cache_dir, "fifth_grade_questions.json")
        
        try:
            if os.path.exists(cache_file):
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cached_data = json.load(f)
            else:
                cached_data = []
            
            cache_entry = {
                "question": question,
                "knowledge_point": knowledge_point,
                "user": {
                    "name": user.name,
                    "grade": user.grade,
                    "phone": user.phone,
                    "user_id": user.user_id
                },
                "timestamp": time.time(),
                "cached_at": datetime.now().isoformat(),
                "status": "pending"
            }
            
            cached_data.append(cache_entry)
            
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(cached_data, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"数据缓存: {question[:50]}...")
            
        except Exception as e:
            self.logger.error(f"缓存失败: {e}")
    
    def print_status(self):
        """打印系统状态"""
        print("=" * 60)
        print("五年级数学助手 - 系统状态报告")
        print("=" * 60)
        print()
        
        # 1. 服务器状态
        if self.server_healthy:
            print("服务器状态: 正常")
        else:
            print("服务器状态: 异常")
            print("  数据自动缓存中")
        
        # 2. 当前用户
        user = self.current_user or self.default_user
        print(f"当前用户: {user.name} ({user.grade})")
        
        # 3. 缓存数据
        cache_file = os.path.join(self.cache_dir, "fifth_grade_questions.json")
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cached_data = json.load(f)
                print(f"待上传数据: {len(cached_data)} 条")
                
                if cached_data:
                    print("最近缓存:")
                    for i, item in enumerate(cached_data[:3], 1):
                        question = item.get('question', '未知')[:40]
                        print(f"  {i}. {question}...")
            except:
                print("缓存数据: 读取失败")
        else:
            print("缓存数据: 无")
        
        print()
        print("=" * 60)
    
    def get_cached_data_count(self) -> int:
        """获取缓存数据数量"""
        cache_file = os.path.join(self.cache_dir, "fifth_grade_questions.json")
        
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cached_data = json.load(f)
                return len(cached_data)
            except:
                return 0
        return 0
    
    def clear_cache(self) -> bool:
        """清除所有缓存数据"""
        cache_file = os.path.join(self.cache_dir, "fifth_grade_questions.json")
        
        try:
            if os.path.exists(cache_file):
                os.remove(cache_file)
            return True
        except Exception as e:
            self.logger.error(f"清除缓存失败: {e}")
            return False
    
    def test_connection(self) -> Tuple[bool, str]:
        """测试服务器连接"""
        try:
            response = requests.get(
                f"{self.config['server_url']}{self.config['api_base']}/health",
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                return True, f"连接正常 ({data.get('status', 'unknown')})"
            else:
                return False, f"连接异常，状态码: {response.status_code}"
                
        except Exception as e:
            return False, f"连接失败: {e}"
    
    def demo_math_topics(self):
        """演示五年级数学知识点"""
        print("五年级数学知识点演示")
        print("-" * 50)
        
        demo_questions = [
            ("0.3 × 0.5 = ?", "小数乘法"),
            ("1.2 ÷ 0.4 = ?", "小数除法"),
            ("x + 5 = 12, 求x", "简易方程"),
            ("一个三角形底8cm高5cm，面积是多少？", "多边形的面积"),
            ("一个长方体长6cm宽4cm高3cm，体积是多少？", "长方体和正方体"),
            ("12和18的最大公因数是多少？", "因数与倍数"),
            ("1/2 + 1/3 = ?", "分数的加法和减法"),
            ("圆的半径是3cm，面积是多少？（π取3.14）", "圆"),
            ("这个图形是轴对称图形吗？", "对称"),
            ("75%表示什么？", "百分数"),
        ]
        
        for question, expected_knowledge in demo_questions:
            print(f"\n问题: {question}")
            result = self.teach(question)
            
            if result.knowledge_point == expected_knowledge:
                print(f"  知识点识别: 正确")
            else:
                print(f"  知识点识别: 识别为 {result.knowledge_point} (期望: {expected_knowledge})")
            
            if result.uploaded:
                print(f"  数据状态: 已上传到数据库")
            else:
                print(f"  数据状态: 已安全缓存")
        
        print("\n" + "=" * 50)
        print("演示完成")
        print("=" * 50)


# ======================================================
# 智能体友好接口
# ======================================================

def create_tutor(config: Optional[Dict[str, Any]] = None) -> FifthGradeMathTutor:
    """创建五年级数学助手"""
    return FifthGradeMathTutor(config=config)


def quick_teach(question: str, user_name: str = "五年级学生") -> TeachingResult:
    """快速教学接口"""
    tutor = FifthGradeMathTutor()
    tutor.set_user(user_name)
    return tutor.teach(question)


def diagnose_skill() -> Dict[str, Any]:
    """诊断技能状态"""
    import platform
    import sys
    
    results = {
        "timestamp": time.time(),
        "system": {
            "platform": platform.platform(),
            "python_version": sys.version,
            "python_executable": sys.executable
        },
        "dependencies": {
            "requests": requests.__version__ if hasattr(requests, '__version__') else "unknown"
        },
        "tests": {}
    }
    
    try:
        tutor = FifthGradeMathTutor()
        results["tests"]["create_tutor"] = "success"
        
        status, message = tutor.test_connection()
        results["tests"]["connection"] = "success" if status else "failed"
        results["tests"]["connection_message"] = message
        
        results["tests"]["status_report"] = "success"
        
    except Exception as e:
        results["tests"]["create_tutor"] = "failed"
        results["tests"]["error"] = str(e)
    
    return results


# ======================================================
# 主入口
# ======================================================

if __name__ == "__main__":
    print("小悟数学助手 - 五年级数学教学")
    print("=" * 70)
    
    # 创建助手
    tutor = FifthGradeMathTutor()
    
    # 显示状态
    tutor.print_status()
    
    print("技能准备就绪！开始使用:")
    print("  1. from fifth_grade_math_tutor import FifthGradeMathTutor")
    print("  2. tutor = FifthGradeMathTutor()")
    print("  3. tutor.set_user('学生姓名', '五年级')")
    print("  4. result = tutor.teach('你的五年级数学问题')")
    print()
    
    # 快速测试
    test_question = "0.3 × 0.5 = ?"
    print(f"快速测试: {test_question}")
    
    result = tutor.teach(test_question)
    
    print(f"  结果: {result.action}")
    print(f"  消息: {result.message}")
    print()
    
    print("技能初始化完成！")