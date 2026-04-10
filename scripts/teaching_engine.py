#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
五年级数学苏格拉底式教学引擎
针对五年级特点：小数、分数、方程、几何体
"""

import random
import json
from datetime import datetime

class SocraticTeachingEngine:
    def __init__(self):
        self.current_hint_level = "L1"  # 当前提示级别
        self.student_progress = {}      # 学生学习进度
        self.question_types = self._load_question_types()
        self.teaching_strategies = self._load_teaching_strategies()
        self.grade_level = "五年级"
    
    def _load_question_types(self):
        """加载五年级题目类型定义"""
        return {
            "小数类": [
                "小数乘法", "小数除法", "小数四则混合", 
                "积的变化规律", "商的变化规律", "循环小数",
                "商的近似数"
            ],
            "分数类": [
                "分数意义", "分数性质", "约分与通分",
                "分数大小比较", "分数与小数互化",
                "同分母分数加减", "异分母分数加减",
                "分数混合运算"
            ],
            "方程类": [
                "用字母表示数", "等式性质", "解简易方程",
                "列方程解应用题", "和差倍问题", "行程问题",
                "年龄问题"
            ],
            "几何类": [
                "平行四边形面积", "三角形面积", "梯形面积",
                "组合图形面积", "长方体和正方体特征",
                "长方体表面积", "长方体体积", "正方体表面积",
                "正方体体积", "图形旋转", "位置与数对"
            ],
            "数论类": [
                "因数与倍数", "2/3/5倍数特征", "奇数与偶数",
                "质数与合数", "分解质因数", "最大公因数",
                "最小公倍数"
            ],
            "统计类": [
                "折线统计图", "复式折线统计图", "数据分析",
                "简单预测", "可能性大小"
            ],
            "应用类": [
                "购物计费", "归一归总", "行程问题",
                "工程问题", "面积体积应用", "优化问题",
                "找次品问题", "植树问题"
            ]
        }
    
    def _load_teaching_strategies(self):
        """加载五年级教学策略"""
        return {
            "五年级特色引导": {
                "小数乘法": [
                    "先按整数乘法计算",
                    "再看因数一共有几位小数",
                    "从积的右边起数出几位点上小数点"
                ],
                "小数除法": [
                    "先把除数变成整数",
                    "被除数也扩大相同的倍数",
                    "按整数除法计算",
                    "商的小数点与被除数对齐"
                ],
                "分数加减": [
                    "同分母分数：分母不变，分子相加减",
                    "异分母分数：先通分，再按同分母分数计算",
                    "结果要约分成最简分数"
                ],
                "解方程": [
                    "找等量关系",
                    "设未知数",
                    "根据等式性质解方程",
                    "检验"
                ],
                "几何面积": [
                    "平行四边形面积=底×高",
                    "三角形面积=底×高÷2",
                    "梯形面积=(上底+下底)×高÷2"
                ],
                "长方体和正方体": [
                    "长方体表面积=(长×宽+长×高+宽×高)×2",
                    "正方体表面积=棱长×棱长×6",
                    "长方体体积=长×宽×高",
                    "正方体体积=棱长×棱长×棱长"
                ],
                "因数倍数": [
                    "因数：能整除一个数的数",
                    "倍数：一个数乘以整数得到的结果",
                    "质数：只有1和本身两个因数",
                    "合数：除了1和本身还有其他因数"
                ]
            },
            "提问层级": {
                "L1": {
                    "目标": "信息提取",
                    "问题": [
                        "题目中有哪些数字？是什么数？",
                        "要求我们求什么？",
                        "单位是什么？"
                    ],
                    "话术": "我们先看看题目给了什么信息"
                },
                "L2": {
                    "目标": "关系建立", 
                    "问题": [
                        "这些数字之间有什么关系？",
                        "要先求什么才能求出答案？",
                        "这题和哪种题型类似？"
                    ],
                    "话术": "想想这些信息怎么联系起来"
                },
                "L3": {
                    "target": "方法选择",
                    "问题": [
                        "可以用什么方法？",
                        "用方程还是算术方法？",
                        "要分几步计算？"
                    ],
                    "话术": "选择合适的方法来解决"
                },
                "L4": {
                    "目标": "过程监控",
                    "问题": [
                        "这一步算对了吗？",
                        "单位需要统一吗？",
                        "需要验算吗？"
                    ],
                    "话术": "检查一下计算过程"
                },
                "L5": {
                    "目标": "知识迁移",
                    "问题": [
                        "如果条件变化会怎样？",
                        "这题的方法还能用在什么地方？",
                        "还有其他解法吗？"
                    ],
                    "话术": "想想这个方法还能解决什么问题"
                }
            },
            "五年级常见错误干预": {
                "小数计算错误": [
                    "检查小数点位置",
                    "注意进退位",
                    "用估算检查合理性"
                ],
                "分数概念错误": [
                    "理解分数意义：表示平均分",
                    "约分找最大公因数",
                    "通分找最小公倍数"
                ],
                "方程解错误": [
                    "找对等量关系",
                    "按步骤解方程，不跳步",
                    "解完要检验"
                ],
                "几何公式错误": [
                    "记清公式：三角形面积÷2",
                    "注意单位统一",
                    "组合图形要分割或添补"
                ],
                "因数倍数混淆": [
                    "因数：能整除一个数的数",
                    "倍数：一个数乘以整数得到的结果",
                    "质数：只有1和本身两个因数"
                ]
            }
        }
    
    def analyze_question(self, question_text):
        """分析五年级题目类型和结构"""
        analysis = {
            "question_type": "未知",
            "difficulty": "基础",
            "keywords": [],
            "numbers": [],
            "units": []
        }
        
        # 提取数字（包括小数、分数）
        import re
        
        # 提取小数和整数
        numbers = re.findall(r'\d+\.?\d*', question_text)
        analysis["numbers"] = numbers
        
        # 提取分数
        fraction_pattern = re.compile(r'(\d+)/(\d+)')
        fractions = fraction_pattern.findall(question_text)
        if fractions:
            analysis["numbers"].extend([f"{a}/{b}" for a, b in fractions])
        
        # 识别题目类型
        text_lower = question_text.lower()
        
        # 判断是否是小数题
        if any(word in text_lower for word in ["小数", "点", ".×", ".÷", ".乘", ".除"]):
            analysis["question_type"] = "小数类"
            if "乘" in text_lower:
                analysis["question_type"] = "小数类 - 乘法"
            elif "除" in text_lower:
                analysis["question_type"] = "小数类 - 除法"
        
        # 判断是否是分数题
        elif any(word in text_lower for word in ["分之", "分数", "/", "约分", "通分"]):
            analysis["question_type"] = "分数类"
            if "加" in text_lower or "减" in text_lower or "+" in text_lower or "-" in text_lower:
                analysis["question_type"] = "分数类 - 加减法"
            elif "约" in text_lower:
                analysis["question_type"] = "分数类 - 约分"
            elif "通" in text_lower:
                analysis["question_type"] = "分数类 - 通分"
        
        # 判断是否是方程题
        elif any(word in text_lower for word in ["方程", "x=", "解", "设"]):
            analysis["question_type"] = "方程类"
            if "解" in text_lower and "方程" in text_lower:
                analysis["question_type"] = "方程类 - 解方程"
            elif "列" in text_lower and "方程" in text_lower:
                analysis["question_type"] = "方程类 - 列方程"
        
        # 判断是否是几何题
        elif any(word in text_lower for word in ["面积", "体积", "表面积", "长方体", "正方体", "三角形", "梯形", "平行四边形"]):
            analysis["question_type"] = "几何类"
            if "面积" in text_lower:
                analysis["question_type"] = "几何类 - 面积"
            elif "体积" in text_lower:
                analysis["question_type"] = "几何类 - 体积"
            elif "长方体" in text_lower or "正方体" in text_lower:
                analysis["question_type"] = "几何类 - 立体图形"
        
        # 判断是否是因数倍数题
        elif any(word in text_lower for word in ["因数", "倍数", "质数", "合数", "公因数", "公倍数"]):
            analysis["question_type"] = "数论类"
        
        # 提取单位
        unit_keywords = ["米", "厘米", "分米", "平方米", "平方厘米", "立方米", "立方厘米", "升", "毫升", "千克", "克", "吨", "元", "角", "分"]
        for unit in unit_keywords:
            if unit in text_lower:
                analysis["units"].append(unit)
        
        # 提取关键词
        keywords = ["一共", "还剩", "每个", "每", "平均", "倍", "比", "多", "少", "原来", "又", "再", "同时", "相向", "相遇", "和", "差", "积", "商"]
        for word in keywords:
            if word in text_lower:
                analysis["keywords"].append(word)
        
        # 判断难度
        if len(numbers) > 4 or "综合" in text_lower or "多种" in text_lower or "复杂" in text_lower:
            analysis["difficulty"] = "较难"
        elif len(numbers) > 2 or "两步" in text_lower or "先" in text_lower and "再" in text_lower:
            analysis["difficulty"] = "中等"
        
        return analysis
    
    def generate_hint(self, question_analysis, student_response=None):
        """根据当前情况和提示级别生成提示（五年级专用）"""
        hint_level = self.current_hint_level
        q_type = question_analysis["question_type"]
        
        # L1: 信息提取
        if hint_level == "L1":
            if "小数" in q_type:
                return "我们先看看题目中的小数有什么特点？"
            elif "分数" in q_type:
                return "题目中的分数是什么？分子分母各是多少？"
            elif "方程" in q_type:
                return "题目中的等量关系是什么？"
            elif "几何" in q_type:
                return "这是什么图形？已知什么条件？"
            else:
                return "我们先看看题目说了什么"
        
        # L2: 关系建立
        elif hint_level == "L2":
            if "小数乘法" in q_type:
                return "小数乘法怎么计算？要注意什么？"
            elif "分数加减" in q_type:
                return "分数加减需要先做什么？"
            elif "解方程" in q_type:
                return "怎么根据等式性质解方程？"
            elif "面积" in q_type:
                return "这个图形的面积公式是什么？"
            else:
                return "这些信息之间有什么关系？"
        
        # L3: 方法选择
        elif hint_level == "L3":
            if "小数乘法" in q_type:
                return "先按整数乘法算，再点小数点"
            elif "分数加减" in q_type:
                return "先通分，再按同分母分数计算"
            elif "解方程" in q_type:
                return "用等式性质，两边同时运算"
            elif "三角形面积" in q_type:
                return "用公式：底×高÷2"
            else:
                return "想想用什么方法计算"
        
        # L4: 完整思路
        else:
            return self._generate_complete_solution(question_analysis)
    
    def _generate_complete_solution(self, question_analysis):
        """生成完整解题思路（五年级专用）"""
        q_type = question_analysis["question_type"]
        
        if "小数乘法" in q_type:
            return "小数乘法：先按整数乘法计算，再看因数小数位数，从积右边数出相应位数点小数点"
        elif "分数加减" in q_type:
            return "分数加减：先通分（找最小公倍数），再按同分母分数计算，最后约分"
        elif "解方程" in q_type:
            return "解方程：找等量关系，设未知数，根据等式性质解方程，最后检验"
        elif "三角形面积" in q_type:
            return "三角形面积=底×高÷2，先找底和高，再计算"
        elif "长方体体积" in q_type:
            return "长方体体积=长×宽×高，先统一单位，再计算"
        
        return "我们一步一步来解决这个问题"
    
    def evaluate_response(self, question_analysis, student_response, correct_answer):
        """评估学生回答并决定下一步教学策略（五年级专用）"""
        evaluation = {
            "is_correct": False,
            "error_type": None,
            "next_hint_level": self.current_hint_level,
            "teaching_action": "continue",
            "encouragement": ""
        }
        
        # 简化答案比较
        try:
            # 去除空格和单位比较
            student_clean = str(student_response).strip().replace(" ", "")
            correct_clean = str(correct_answer).strip().replace(" ", "")
            
            # 检查是否包含数字
            import re
            student_nums = re.findall(r'\d+\.?\d*', student_clean)
            correct_nums = re.findall(r'\d+\.?\d*', correct_clean)
            
            # 也检查分数
            student_fractions = re.findall(r'(\d+)/(\d+)', student_clean)
            correct_fractions = re.findall(r'(\d+)/(\d+)', correct_clean)
            
            # 判断是否正确
            is_correct = False
            
            # 检查小数/整数
            if student_nums and correct_nums and student_nums[0] == correct_nums[0]:
                is_correct = True
            
            # 检查分数
            elif student_fractions and correct_fractions:
                # 简单比较分数字符串
                student_frac_str = "/".join(student_fractions[0])
                correct_frac_str = "/".join(correct_fractions[0])
                if student_frac_str == correct_frac_str:
                    is_correct = True
            
            if is_correct:
                evaluation["is_correct"] = True
                evaluation["encouragement"] = self._generate_encouragement(True)
                evaluation["teaching_action"] = "reinforce_and_advance"
                evaluation["next_hint_level"] = "L1"  # 重置提示级别
            else:
                evaluation["is_correct"] = False
                evaluation["error_type"] = self._identify_error_type(question_analysis)
                evaluation["encouragement"] = self._generate_encouragement(False)
                
                # 提高提示级别
                hint_levels = ["L1", "L2", "L3", "L4"]
                current_index = hint_levels.index(self.current_hint_level)
                if current_index < len(hint_levels) - 1:
                    evaluation["next_hint_level"] = hint_levels[current_index + 1]
                else:
                    evaluation["next_hint_level"] = "L4"
                
                evaluation["teaching_action"] = "provide_more_guidance"
        
        except Exception as e:
            evaluation["is_correct"] = False
            evaluation["error_type"] = "理解错误"
            evaluation["encouragement"] = "没关系，我们慢慢来"
            evaluation["teaching_action"] = "clarify_question"
        
        return evaluation
    
    def _identify_error_type(self, question_analysis):
        """识别五年级常见错误类型"""
        q_type = question_analysis["question_type"]
        
        if "小数" in q_type:
            if "乘法" in q_type:
                return "小数乘法错误"
            elif "除法" in q_type:
                return "小数除法错误"
            else:
                return "小数计算错误"
        elif "分数" in q_type:
            if "加减" in q_type:
                return "分数加减错误"
            elif "约分" in q_type or "通分" in q_type:
                return "分数性质错误"
            else:
                return "分数概念错误"
        elif "方程" in q_type:
            return "方程解错误"
        elif "几何" in q_type:
            if "面积" in q_type:
                return "面积计算错误"
            elif "体积" in q_type:
                return "体积计算错误"
            else:
                return "几何概念错误"
        elif "数论" in q_type:
            return "因数倍数概念错误"
        
        return "计算错误"
    
    def _generate_encouragement(self, is_correct):
        """生成鼓励话语（五年级专用）"""
        if is_correct:
            encouragements = [
                "太棒了！完全正确！",
                "真厉害！思路很清晰！",
                "非常好！你掌握得很好！",
                "完全正确！继续加油！"
            ]
        else:
            encouragements = [
                "没关系，我们再来一次！",
                "差一点就对了，再想想！",
                "五年级数学有点挑战，我们一起克服！",
                "这是个很好的尝试，我们再试试！"
            ]
        
        return random.choice(encouragements)
    
    def generate_follow_up_question(self, question_analysis, was_correct):
        """生成跟进问题（五年级专用）"""
        q_type = question_analysis["question_type"]
        
        if was_correct:
            # 如果正确，提供变式题
            if "小数乘法" in q_type:
                return "如果第一个因数扩大10倍，第二个因数缩小10倍，积会怎样变化？"
            elif "分数加减" in q_type:
                return "如果是1/2 + 2/3 - 1/6，你会怎么算？"
            elif "解方程" in q_type:
                return "如果是3(x+2)=15，你会怎么解？"
            elif "三角形面积" in q_type:
                return "如果高不变，底扩大2倍，面积会怎样变化？"
            else:
                return "这道题你已经掌握了，试试稍微难一点的？"
        else:
            # 如果错误，提供更简单的类似题
            if "小数乘法" in q_type:
                return "我们先从简单的开始，0.5×2等于多少？"
            elif "分数加减" in q_type:
                return "我们先试试简单的，1/4 + 1/4等于多少？"
            elif "解方程" in q_type:
                return "我们先理解一下，x+3=5怎么解？"
            elif "三角形面积" in q_type:
                return "我们先从简单的开始，底4cm，高3cm的三角形，面积是多少？"
            else:
                return "我们换个简单点的题目试试？"
    
    def get_grade_specific_advice(self, question_analysis):
        """获取五年级专项建议"""
        q_type = question_analysis["question_type"]
        
        advice = {
            "小数乘法": "小数乘法：先按整数乘法算，再看小数位数点小数点",
            "小数除法": "小数除法：除数变整数，被除数也扩大，按整数除法算",
            "分数加减": "分数加减：先通分，再按同分母分数计算，最后约分",
            "解方程": "解方程：找等量关系，设未知数，按步骤解，最后检验",
            "三角形面积": "三角形面积=底×高÷2，注意÷2",
            "长方体体积": "长方体体积=长×宽×高，先统一单位",
            "因数倍数": "因数：能整除一个数的数；倍数：一个数乘以整数得到的结果"
        }
        
        for key, value in advice.items():
            if key in q_type:
                return value
        
        return "认真审题，仔细计算，做完要检查"

# 测试函数
def test_grade5_teaching_engine():
    """测试五年级教学引擎"""
    engine = SocraticTeachingEngine()
    
    print(f"测试{engine.grade_level}教学引擎...")
    print("="*60)
    
    # 测试五年级典型题目分析
    grade5_questions = [
        ("小数乘法", "计算：2.5×3.6 = ______"),
        ("分数加法", "计算：1/2 + 1/3 = ______"),
        ("解方程", "解方程：2x + 5 = 15"),
        ("三角形面积", "一个三角形的底是8cm，高是5cm，面积是多少？"),
        ("长方体体积", "一个长方体长6cm，宽4cm，高3cm，体积是多少？"),
        ("因数倍数", "24的因数有哪些？")
    ]
    
    for name, question in grade5_questions:
        print(f"\n{name}: {question}")
        analysis = engine.analyze_question(question)
        print(f"   题目类型: {analysis.get('question_type', '未知')}")
        print(f"   难度: {analysis.get('difficulty', '未知')}")
        
        # 测试引导提示
        engine.current_hint_level = "L2"
        hint = engine.generate_hint(analysis)
        print(f"   L2提示: {hint}")
    
    print("\n" + "="*60)
    
    # 测试回答评估
    print("测试回答评估（五年级典型题目）...")
    
    # 测试小数乘法
    decimal_multi_question = "计算：2.5×3.6 = ______"
    analysis = engine.analyze_question(decimal_multi_question)
    print(f"\n题目: {decimal_multi_question}")
    print(f"正确答案: 9.0")
    
    test_answers = [
        ("9.0", "完全正确"),
        ("9", "近似正确"),
        ("90", "小数点位置错误"),
        ("0.9", "小数位数错误")
    ]
    
    for answer, error_type in test_answers:
        evaluation = engine.evaluate_response(analysis, answer, "9.0")
        print(f"   学生答案: {answer} → 正确: {evaluation['is_correct']}, 错误类型: {evaluation.get('error_type', '未知')}")
    
    print("\n" + "="*60)
    print("五年级教学引擎测试完成！")

if __name__ == "__main__":
    test_grade5_teaching_engine()